"""Tests for bgrl.td.network."""

# Tests for the neural network in bgrl/td/network.py.
# They check the shape and range of the output, the number of weights, the starting weights,
# that gradients work for training, and that saving and loading a checkpoint works.
# Run with: pytest tests/test_network.py

import numpy as np
import pytest

torch = pytest.importorskip("torch")  # skip these tests if torch isn't installed

from bgrl.board import initial_board, make_board
from bgrl.encoding import NUM_FEATURES, encode_batch
from bgrl.moves import legal_boards
from bgrl.td.network import TDNet


# ------------------------------------------------------------ _candidates
# What it does: makes real network input, exactly the way the TD agent makes it.
# It takes the 16 legal plays of an opening 3-1 roll and encodes them with on_roll=False.
# Returns: a 16 x 198 table of numbers. Used by most tests below.
def _candidates():
    # the 16 legal plays for an opening 3-1, encoded the way the agent will do it
    boards = legal_boards(initial_board(), (3, 1))
    return encode_batch(boards, on_roll=False)


# ------------------------------------------------------------ test_output_shape_one_value_per_position
# Checks: 16 positions in -> 16 win chances out (one number per position).
# Why: the agent needs exactly one score per candidate move to pick the best.
def test_output_shape_one_value_per_position():
    net = TDNet(seed=0)
    x = _candidates()
    assert net(x).shape == (len(x),)


# ------------------------------------------------------------ test_single_position_works
# Checks: one position on its own (198 numbers, not a table) also works and gives 1 number.
# Why: the trainer sometimes evaluates a single position.
def test_single_position_works():
    net = TDNet(seed=0)
    assert net(_candidates()[0]).shape == (1,)


# ------------------------------------------------------------ test_outputs_are_probabilities
# Checks: every output is strictly between 0 and 1.
# Why: the output is read as a win probability; the sigmoid should guarantee this.
def test_outputs_are_probabilities():
    net = TDNet(seed=0)
    v = net.evaluate(_candidates())
    assert np.all((v > 0) & (v < 1))


# ------------------------------------------------------------ test_untrained_net_is_close_to_half
# Checks: before training, every position looks close to 50/50 (within 0.3 to 0.7).
# Why: small starting weights keep the sigmoids near 0.5, so the net starts with no opinion.
def test_untrained_net_is_close_to_half():
    # small starting weights -> sigmoid near the middle
    net = TDNet(seed=0)
    v = net.evaluate(_candidates())
    assert np.all(np.abs(v - 0.5) < 0.2)


# ------------------------------------------------------------ test_parameter_count
# Checks: the number of weights is 198*H + H + H + 1 (8,001 for 40 hidden, 16,001 for 80).
# Why: confirms the layers are built with the right sizes.
def test_parameter_count():
    assert TDNet(n_hidden=40).num_parameters() == 198 * 40 + 40 + 40 + 1   # 8,001
    assert TDNet(n_hidden=80).num_parameters() == 198 * 80 + 80 + 80 + 1   # 16,001


# ------------------------------------------------------------ test_starting_weights_are_small
# Checks: every starting weight is inside -0.1 .. +0.1 (our INIT_RANGE).
# Why: large starting weights would push the sigmoids to 0 or 1, where learning is slow.
def test_starting_weights_are_small():
    net = TDNet(seed=0, init_range=0.1)
    for p in net.parameters():
        assert p.abs().max().item() <= 0.1


# ------------------------------------------------------------ test_same_seed_same_weights
# Checks: two nets built with the same seed give exactly the same outputs.
# Why: needed to repeat a training run exactly.
def test_same_seed_same_weights():
    a, b = TDNet(seed=7), TDNet(seed=7)
    x = _candidates()
    assert np.array_equal(a.evaluate(x), b.evaluate(x))


# ------------------------------------------------------------ test_different_seed_different_weights
# Checks: different seeds give different nets.
# Why: proves the seed is really used, so runs with other seeds are truly different.
def test_different_seed_different_weights():
    x = _candidates()
    assert not np.array_equal(TDNet(seed=1).evaluate(x), TDNet(seed=2).evaluate(x))


# ------------------------------------------------------------ test_wrong_input_size_raises
# Checks: input with the wrong length (197 instead of 198) gives a clear error.
# Why: a silent wrong-size input would give meaningless results.
def test_wrong_input_size_raises():
    with pytest.raises(ValueError):
        TDNet()(np.zeros((3, NUM_FEATURES - 1), dtype=np.float32))


# ------------------------------------------------------------ test_evaluate_returns_numpy_without_gradients
# Checks: evaluate() (used for playing) gives back a plain numpy array.
# Why: the agent works with numpy, and playing doesn't need gradients.
def test_evaluate_returns_numpy_without_gradients():
    v = TDNet(seed=0).evaluate(_candidates())
    assert isinstance(v, np.ndarray)


# ------------------------------------------------------------ test_forward_keeps_gradients_for_training
# Checks: net(...) keeps gradients for all 4 weight groups.
# Why: TD(lambda) needs the gradient of the output with respect to every weight
# to update the weights (this is the link between the network and the RL trainer).
def test_forward_keeps_gradients_for_training():
    # the trainer needs d(output)/d(weights) for the TD(lambda) update
    net = TDNet(seed=0)
    v = net(encode_batch([make_board(own={6: 2}, opp={20: 2})], on_roll=False))[0]
    grads = torch.autograd.grad(v, list(net.parameters()))
    assert len(grads) == 4                      # hidden W, hidden b, output W, output b
    assert all(g is not None for g in grads)


# ------------------------------------------------------------ test_new_net_has_empty_extra
# Checks: a brand-new net starts with no saved notes.
def test_new_net_has_empty_extra():
    assert TDNet(seed=0).extra == {}


# ------------------------------------------------------------ test_save_accepts_numpy_numbers_in_extra
# Checks: notes with numpy numbers inside (even nested ones) save without errors,
# and load back as plain Python numbers and lists.
# Why: load() uses weights_only=True, which refuses numpy objects, so save() must convert them.
def test_save_accepts_numpy_numbers_in_extra(tmp_path):
    # load() uses weights_only=True, which refuses numpy objects, so save() must convert them
    path = tmp_path / "np_extra.pt"
    TDNet(seed=0).save(path, extra={"alpha": np.float64(0.1), "games": np.int64(5),
                                    "curve": np.array([0.5, 0.6]), "nested": {"lam": np.float32(0.5)}})
    extra = TDNet.load(path).extra
    assert extra == {"alpha": 0.1, "games": 5, "curve": [0.5, 0.6], "nested": {"lam": 0.5}}
    assert type(extra["alpha"]) is float and type(extra["games"]) is int


# ------------------------------------------------------------ test_save_and_load_give_same_outputs
# Checks: save a net, load it back -> same size, same notes, exactly the same outputs.
# Why: a tested or played checkpoint must be the same net that was trained.
# tmp_path is a temporary folder pytest gives us, deleted after the test.
def test_save_and_load_give_same_outputs(tmp_path):
    net = TDNet(n_hidden=40, seed=3)
    path = tmp_path / "td_test.pt"
    net.save(path, extra={"games_trained": 0})
    loaded = TDNet.load(path)
    x = _candidates()
    assert loaded.n_hidden == 40
    assert loaded.extra["games_trained"] == 0
    assert np.array_equal(net.evaluate(x), loaded.evaluate(x))
