"""Value network for the TD(lambda) agent (Phase 2).

Takes a board encoded as 198 numbers and returns one number: the estimated
probability that "we" win from that position.

    input  (N, 198)  float32   from bgrl.encoding.encode_batch(...)
    hidden (N, H)    sigmoid   H = 40 by default (try 80 too)
    output (N,)      sigmoid   win probability, between 0 and 1

What the output means (team decision, keep it the same in every file):
    we evaluate the position AFTER our move, encoded with on_roll=False,
    and the output is the probability that the player who just moved wins.

Tags used in the comments:
    REF:     the value or idea comes from a paper or book (listed at the bottom)
    CHOICE:  our own choice, a setting we can experiment with
"""

# What this file does: it is the "brain" of the TD agent.
# It turns 198 numbers (one board) into 1 number (the chance of winning).
# It knows nothing about boards, dice or rules, so it stays small and easy to test.
#
# Who uses it:
#   bgrl/agents/td_agent.py -> net.evaluate(...) scores every legal move, the agent picks the best
#   bgrl/td/train.py        -> net(...) with gradients, so TD(lambda) can update the weights
#   training script         -> builds the net and saves checkpoints with net.save(...)
#   make_agent("td:<file>") -> TDNet.load(...) loads a trained net for tests and the GUI
#   scripts/evaluate_td.py  -> loads a checkpoint to draw the weights heatmap
#
# This file is not reinforcement learning by itself. It only stores the value function V(s).
# The RL part (self-play, rewards, TD error, eligibility traces) is in bgrl/td/train.py.

from __future__ import annotations

from pathlib import Path

import numpy as np
import torch
from torch import nn

# NUM_FEATURES = 198, the length of Tesauro's board encoding written in encoding.py.
# We import it instead of typing 198 again, so the two files can never disagree.
from bgrl.encoding import NUM_FEATURES

# Number of hidden units (the "pattern detectors") used when no size is given.
# REF: Tesauro (1992) used 40 and 80 hidden units with the raw 198-input encoding,
# and the final TD-Gammon 2.1 used 80 (Tesauro 1995).
# CHOICE: we start with 40 because it trains faster, and compare it with 80 in our experiments.
DEFAULT_HIDDEN = 40

# Starting weights are random numbers between -0.1 and +0.1.
# CHOICE: Tesauro only says "small random values" without an exact range, so this range is ours.
# Small: the sigmoids start near the middle (about 0.5), where they learn fastest.
# Random: every hidden unit starts different, so each can learn a different pattern.
INIT_RANGE = 0.1


# ------------------------------------------------------------ TDNet (class)
# What it is: the whole neural network, 198 inputs -> H hidden units -> 1 output.
# How it works: each hidden unit adds up the 198 inputs (each times its own weight),
# squashes the total into 0..1 with a sigmoid, and the output unit does the same with
# the hidden units. The final number is the win probability.
# Built on nn.Module, PyTorch's base class for networks, which keeps track of the weights
# and lets PyTorch work out the gradients the trainer needs.
class TDNet(nn.Module):
    """198 -> H (sigmoid) -> 1 (sigmoid). Outputs a win probability."""

    # -------------------------------------------------------- __init__
    # What it does: builds a new network with two layers and small random starting weights.
    # Inputs:
    #   n_hidden   - number of hidden units (default 40, we also try 80)
    #   n_inputs   - inputs per position, always 198 for our encoding
    #   init_range - starting weights are picked between -init_range and +init_range
    #   seed       - fixed number so the same starting weights come out every time
    # Returns: nothing, it sets up the network object.
    # Used by: the trainer (new net at the start of training) and load() (empty net to fill).
    def __init__(
        self,
        n_hidden: int = DEFAULT_HIDDEN,
        n_inputs: int = NUM_FEATURES,
        init_range: float = INIT_RANGE,
        seed: int | None = None,
    ) -> None:
        # Required first line for every PyTorch network, it sets up the parent class.
        super().__init__()
        # Remember the sizes, so save() can write them and load() can rebuild the same shape.
        self.n_inputs = n_inputs
        self.n_hidden = n_hidden
        self.init_range = init_range
        # Notes saved with the weights (games trained, alpha, lambda, ...); filled in by load().
        self.extra: dict = {}

        # Layer 1: every input connects to every hidden unit
        # (198 * H weights + H biases).
        self.hidden = nn.Linear(n_inputs, n_hidden)
        # Layer 2: every hidden unit connects to the single output
        # (H weights + 1 bias).
        self.output = nn.Linear(n_hidden, 1)

        # Replace PyTorch's default starting weights with our own small random ones.
        self.reset_weights(init_range, seed)

    # -------------------------------------------------------- reset_weights
    # What it does: sets every weight and bias to a random number between -init_range and +init_range.
    # Why: small weights keep the sigmoids near 0.5, where learning is fastest;
    # random weights make every hidden unit different, so they learn different patterns.
    # Inputs: init_range (size of the weights), seed (same seed = same weights).
    # Returns: nothing, it changes the weights in place.
    # Used by: __init__ when the net is built; can also be called to start a net over.
    def reset_weights(self, init_range: float = INIT_RANGE, seed: int | None = None) -> None:
        """Set every weight and bias to a small random value in [-init_range, init_range]."""
        # Our own random number generator, so the same seed always gives the same weights
        # (reproducible runs), without changing PyTorch's shared random numbers elsewhere.
        gen = torch.Generator()
        # With a seed: same weights every time. Without one: different weights every time.
        if seed is not None:
            gen.manual_seed(seed)
        else:
            gen.seed()
        # no_grad: we're just setting values here, not learning, so PyTorch doesn't track it.
        with torch.no_grad():
            # parameters() = the 4 groups: hidden weights, hidden biases, output weights, output bias.
            for p in self.parameters():
                # torch.rand gives [0, 1) -> * 2 - 1 gives [-1, 1) -> * range
                p.copy_((torch.rand(p.shape, generator=gen) * 2 - 1) * init_range)

    # -------------------------------------------------------- forward
    # What it does: the main calculation, encoded positions in, win probabilities out.
    # PyTorch calls it when you write net(x).
    # Inputs: x, a table of N positions x 198 numbers (or one position of 198 numbers).
    # Returns: N win probabilities between 0 and 1, as a PyTorch tensor.
    # Keeps gradients: PyTorch remembers how the output depends on each weight,
    # which TD(lambda) needs in order to update the weights.
    # Used by: the trainer during learning, and evaluate() during play.
    def forward(self, x: np.ndarray | torch.Tensor) -> torch.Tensor:
        """Win probabilities for a batch of encoded positions.

        x: shape (N, 198), or a single position of shape (198,).
        Returns a tensor of shape (N,) with values between 0 and 1.
        Gradients are kept, so the trainer can use this for TD updates.
        """
        # encode_batch() gives a numpy array, PyTorch needs a tensor.
        x = _to_tensor(x)
        # Allow a single position too: (198,) -> (1, 198)
        if x.dim() == 1:
            x = x.unsqueeze(0)
        # Safety check: stop with a clear message if a position doesn't have 198 numbers.
        if x.shape[1] != self.n_inputs:
            raise ValueError(f"expected {self.n_inputs} inputs per position, got {x.shape[1]}")

        # REF: sigmoid units in the hidden and output layers, as in TD-Gammon (Tesauro 1992, 1995).
        # Each hidden unit: weighted sum of the 198 inputs + bias, squashed into 0..1
        # = "how strongly do I see my pattern in this position".
        h = torch.sigmoid(self.hidden(x))
        # Output: weighted sum of the hidden units + bias, squashed into 0..1
        # so it can be read as a probability of winning.
        v = torch.sigmoid(self.output(h))
        # (N, 1) -> (N,) so callers get one number per position
        return v.squeeze(1)

    # -------------------------------------------------------- evaluate
    # What it does: gives the same answer as forward(), but only for playing.
    # Difference from forward(): no gradients are tracked (faster, less memory),
    # and the result comes back as a numpy array instead of a tensor.
    # Inputs: x, encoded positions (N x 198).
    # Returns: N win probabilities as a numpy array.
    # Used by: the TD agent to score every legal move and pick the highest.
    @torch.no_grad()
    def evaluate(self, x: np.ndarray | torch.Tensor) -> np.ndarray:
        """Same as forward but no gradients and returns numpy. Use this for playing."""
        # no_grad = don't track gradients, which is faster and uses less memory.
        # The agent and the test games only need the numbers, not learning.
        return self.forward(x).numpy()

    # -------------------------------------------------------- num_parameters
    # What it does: counts every weight and bias in the network.
    # Formula: 198 * H (input weights) + H (hidden biases) + H (output weights) + 1 (output bias).
    # Returns: 8,001 for 40 hidden units, 16,001 for 80.
    # Used by: the tests, and handy for the report.
    def num_parameters(self) -> int:
        """Total weights + biases. 40 hidden -> 8,001, 80 hidden -> 16,001."""
        # numel() = how many numbers are in one group; we add up all 4 groups.
        return sum(p.numel() for p in self.parameters())

    # -------------------------------------------------------- save
    # What it does: writes the network to a checkpoint file (.pt).
    # Why: so training progress isn't lost, and a trained net can be tested or played later.
    # Inputs:
    #   path  - where to save, e.g. runs/<run>/train/games_010000.pt
    #   extra - notes to keep with the weights, e.g. games trained, alpha, lambda, seed
    # Saves: the sizes, all weights and biases, and the notes.
    # Returns: nothing.
    # Used by: the trainer, every time it saves a checkpoint.
    def save(self, path: str | Path, extra: dict | None = None) -> None:
        """Write the network to a checkpoint file (e.g. checkpoints/td_40h_10000.pt).

        extra: anything worth remembering with the weights, e.g.
        {"games_trained": 10000, "alpha": 0.1, "lam": 0.7, "seed": 42}.
        """
        path = Path(path)
        # Create the folder if it doesn't exist yet.
        path.parent.mkdir(parents=True, exist_ok=True)
        # Save the sizes too, so load() can rebuild the right shape by itself.
        torch.save(
            {
                "n_inputs": self.n_inputs,
                "n_hidden": self.n_hidden,
                "init_range": self.init_range,
                # state_dict() = all the weights and biases, by name.
                "state_dict": self.state_dict(),
                # numpy numbers (e.g. np.float64) are turned into plain Python ones,
                # because load() with weights_only=True refuses numpy objects.
                "extra": _plain(extra or {}),
            },
            path,
        )

    # -------------------------------------------------------- load
    # What it does: rebuilds a network from a checkpoint file written by save().
    # How: reads the saved sizes, builds an empty net of that size, then copies the saved
    # weights into it, so it gives exactly the same outputs as when it was saved.
    # Inputs: path to the .pt file.
    # Returns: the loaded TDNet (with its notes in net.extra).
    # classmethod: called on the class itself, like TDNet.load("file.pt").
    # Used by: make_agent("td:<file>") for tests and the GUI, and evaluate_td.py for the heatmap.
    @classmethod
    def load(cls, path: str | Path) -> TDNet:
        """Rebuild a network from a checkpoint written by save()."""
        # weights_only=True only loads plain data and tensors
        # (safer than loading any Python object from a file).
        # map_location="cpu" so a file saved on any computer loads on ours.
        ckpt = torch.load(Path(path), map_location="cpu", weights_only=True)
        # Build an empty net of the saved size, then copy the saved weights into it.
        net = cls(n_hidden=ckpt["n_hidden"], n_inputs=ckpt["n_inputs"],
                  init_range=ckpt["init_range"])
        net.load_state_dict(ckpt["state_dict"])
        # Bring back the notes too (games trained, settings, ...); older files may not have them.
        net.extra = ckpt.get("extra", {})
        return net


# ------------------------------------------------------------ _to_tensor
# What it does: turns the input into a float32 PyTorch tensor.
# Why: encode_batch() gives a numpy array, but PyTorch layers only accept tensors.
# Inputs: x, a numpy array or a tensor.
# Returns: a float32 tensor.
# Used by: forward(). The leading underscore means it's a helper for this file only.
def _to_tensor(x: np.ndarray | torch.Tensor) -> torch.Tensor:
    """encode_batch() gives a numpy float32 array; PyTorch needs a tensor."""
    # Already a tensor: just make sure it holds float32 numbers.
    if isinstance(x, torch.Tensor):
        return x.float()
    # numpy -> tensor (from_numpy shares the same memory, so no copy is needed).
    return torch.from_numpy(np.asarray(x, dtype=np.float32))


# ------------------------------------------------------------ _plain
# What it does: replaces every numpy value with a plain Python value (int, float, list),
# also inside dicts and lists, e.g. np.float64(0.1) -> 0.1.
# Why: load() uses weights_only=True for safety, and that refuses numpy objects,
# so the notes must be plain Python before they're saved.
# Inputs: any value (dict, list, numpy number, normal number, text, ...).
# Returns: the same value with all numpy parts converted.
# Used by: save(), on the "extra" notes. It calls itself to go inside nested dicts and lists.
def _plain(value):
    """Turn numpy scalars/arrays (also inside dicts and lists) into plain Python values."""
    # A dict: clean each value inside it.
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    # A list or tuple: clean each item (tuples come back as lists).
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    # A numpy number or array: .tolist() gives plain Python numbers or lists.
    if isinstance(value, (np.generic, np.ndarray)):
        return value.tolist()
    # Anything else (int, float, str, ...) is already fine.
    return value
