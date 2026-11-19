"""Phase 2: TD(lambda) learning (value network and self-play trainer)."""

# This folder (bgrl.td) is the learning part of the project:
# network.py holds the neural network, train.py holds the self-play trainer.
# Importing them here means other files can just write "from bgrl.td import TDNet"
# instead of the longer "from bgrl.td.network import TDNet".

from bgrl.td.network import TDNet
from bgrl.td.train import TDTrainer, TrainingGameStats

# __all__ lists the names that "from bgrl.td import *" gives you.
__all__ = ["TDNet", "TDTrainer", "TrainingGameStats"]
