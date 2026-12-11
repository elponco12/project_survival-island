"""Pengujian validasi input CLI dan alur keluar."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from main import dispatch, read_int, read_yes_no
from services.game_service import create_game


class TestCliInput(unittest.TestCase):
    def run_with_inputs(self, func, inputs, *args):
        with patch("builtins.input", side_effect=inputs):
            with redirect_stdout(io.StringIO()):
                return func(*args)

    def test_read_int_retries_invalid_text(self) -> None:
        value = self.run_with_inputs(read_int, ["abc", "", "7"], "Pilih: ", 0, 10)
        self.assertEqual(value, 7)

    def test_read_int_retries_out_of_range(self) -> None:
        value = self.run_with_inputs(read_int, ["99", "-1", "3"], "Pilih: ", 0, 5)
        self.assertEqual(value, 3)

    def test_read_yes_no_accepts_variants(self) -> None:
        self.assertTrue(self.run_with_inputs(read_yes_no, ["salah", "y"], "? "))
        self.assertFalse(self.run_with_inputs(read_yes_no, ["n"], "? "))

    def test_menu_exit_returns_false(self) -> None:
        game = create_game()
        with redirect_stdout(io.StringIO()):
            self.assertFalse(dispatch(game, 0))
            self.assertTrue(dispatch(game, 1))


if __name__ == "__main__":
    unittest.main()
