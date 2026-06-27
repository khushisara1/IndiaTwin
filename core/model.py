import torch
import torch.nn as nn

class ConvLSTMCell(nn.Module):
    def __init__(self, in_channels, hidden_channels, kernel_size=3):
        super().__init__()
        pad = kernel_size // 2
        self.hidden_channels = hidden_channels
        self.conv = nn.Conv2d(
            in_channels + hidden_channels,
            4 * hidden_channels,
            kernel_size, padding=pad
        )

    def forward(self, x, h, c):
        combined = torch.cat([x, h], dim=1)
        gates = self.conv(combined)
        i, f, o, g = gates.chunk(4, dim=1)
        i, f, o = torch.sigmoid(i), torch.sigmoid(f), torch.sigmoid(o)
        g = torch.tanh(g)
        c_next = f * c + i * g
        h_next = o * torch.tanh(c_next)
        return h_next, c_next

class ConvLSTM(nn.Module):
    def __init__(self, in_channels=1, hidden=32, out_channels=1):
        super().__init__()
        self.cell = ConvLSTMCell(in_channels, hidden)
        self.decoder = nn.Conv2d(hidden, out_channels, 1)

    def forward(self, x):
        # x shape: (batch, time, channels, H, W)
        B, T, C, H, W = x.shape
        h = torch.zeros(B, 32, H, W, device=x.device)
        c = torch.zeros(B, 32, H, W, device=x.device)
        for t in range(T):
            h, c = self.cell(x[:, t], h, c)
        return self.decoder(h)  # (batch, 1, H, W)