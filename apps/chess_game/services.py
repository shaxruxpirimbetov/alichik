"""Правила партии: все проверки делаются на сервере, браузеру не доверяем."""
import random

import chess
from django.db import transaction

from .models import ChessMatch

REASONS = {
    chess.Termination.CHECKMATE: "мат",
    chess.Termination.STALEMATE: "пат",
    chess.Termination.INSUFFICIENT_MATERIAL: "недостаточно фигур",
    chess.Termination.SEVENTYFIVE_MOVES: "правило 75 ходов",
    chess.Termination.FIVEFOLD_REPETITION: "пятикратное повторение",
    chess.Termination.FIFTY_MOVES: "правило 50 ходов",
    chess.Termination.THREEFOLD_REPETITION: "троекратное повторение",
}


class ChessError(Exception):
    pass


def accept(match_id, owner):
    with transaction.atomic():
        match = ChessMatch.objects.select_for_update().get(pk=match_id)
        if match.status != ChessMatch.Status.PENDING:
            raise ChessError("Эта заявка уже неактуальна.")
        if not match.is_online:
            raise ChessError("Игрок ушёл с сайта. Принять можно, только пока он на сайте.")
        match.owner = owner
        match.status = ChessMatch.Status.ACTIVE
        match.challenger_is_white = random.choice([True, False])
        match.save()
    return match


def make_move(match_id, user, uci):
    with transaction.atomic():
        match = ChessMatch.objects.select_for_update().get(pk=match_id)
        if match.status != ChessMatch.Status.ACTIVE:
            raise ChessError("Партия не идёт.")
        board = match.board()
        turn = "white" if board.turn == chess.WHITE else "black"
        if match.color_of(user) != turn:
            raise ChessError("Сейчас не ваш ход.")
        try:
            move = chess.Move.from_uci(uci)
        except ValueError:
            raise ChessError("Неверный формат хода.")
        if move not in board.legal_moves:
            raise ChessError("Так ходить нельзя.")
        board.push(move)
        match.moves = f"{match.moves} {move.uci()}".strip()

        outcome = board.outcome(claim_draw=True)
        if outcome:
            match.status = ChessMatch.Status.FINISHED
            reason = REASONS.get(outcome.termination, "конец игры")
            if outcome.winner is None:
                match.result = f"Ничья: {reason}"
            else:
                side = "белые" if outcome.winner == chess.WHITE else "чёрные"
                match.result = f"Победили {side}: {reason}"
        match.save()
    return match


def resign(match_id, user):
    with transaction.atomic():
        match = ChessMatch.objects.select_for_update().get(pk=match_id)
        color = match.color_of(user)
        if match.status != ChessMatch.Status.ACTIVE or not color:
            raise ChessError("Партия не идёт.")
        side = "чёрные" if color == "white" else "белые"
        match.status = ChessMatch.Status.FINISHED
        match.result = f"Победили {side}: соперник сдался"
        match.save()
    return match


def state(match, user):
    board = match.board()
    color = match.color_of(user)
    turn = "white" if board.turn == chess.WHITE else "black"
    moves = match.moves.split()
    active = match.status == ChessMatch.Status.ACTIVE
    is_challenger = user.pk == match.challenger_id
    return {
        "id": match.pk,
        "status": match.status,
        "result": match.result,
        "fen": board.fen(),
        "turn": turn,
        "my_color": color,
        "legal_moves": [m.uci() for m in board.legal_moves] if active and color == turn else [],
        "last_move": moves[-1] if moves else None,
        "check": board.is_check(),
        "opponent": "Хозяин сайта" if is_challenger else match.challenger.username,
    }
