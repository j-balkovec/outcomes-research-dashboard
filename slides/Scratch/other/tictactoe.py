import argparse
import math
import random
import sys
import time
from collections import defaultdict

EMPTY = " "
MARKS = ("X", "O")
WIN_LINES = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)
RESET, BOLD, CYAN, BLUE, PINK, GREEN, YELLOW, DIM = (
    "\033[0m",
    "\033[1m",
    "\033[96m",
    "\033[94m",
    "\033[95m",
    "\033[92m",
    "\033[93m",
    "\033[2m",
)


def color(text, code, enabled=True):
    return f"{code}{text}{RESET}" if enabled else str(text)


def move_name(move):
    return f"{'ABC'[move % 3]}{move // 3 + 1}"


def parse_move(value):
    cleaned = value.strip().upper().replace(" ", "")
    if cleaned in {"Q", "QUIT", "EXIT"}:
        raise KeyboardInterrupt
    if len(cleaned) == 2 and cleaned[0] in "ABC" and cleaned[1] in "123":
        return (int(cleaned[1]) - 1) * 3 + "ABC".index(cleaned[0])
    if len(cleaned) == 1 and cleaned in "123456789":
        return int(cleaned) - 1
    return None


class Board:
    def __init__(self, cells=None):
        self.cells = list(cells or EMPTY * 9)

    def copy(self):
        return Board(self.cells)

    def moves(self):
        return [i for i, value in enumerate(self.cells) if value == EMPTY]

    def play(self, move, mark):
        if move not in range(9) or self.cells[move] != EMPTY or mark not in MARKS:
            return False
        self.cells[move] = mark
        return True

    def undo(self, move):
        self.cells[move] = EMPTY

    def winner(self):
        for a, b, c in WIN_LINES:
            if (
                self.cells[a] != EMPTY
                and self.cells[a] == self.cells[b] == self.cells[c]
            ):
                return self.cells[a]
        return None

    def winning_line(self):
        for line in WIN_LINES:
            if self.cells[line[0]] != EMPTY and len({self.cells[i] for i in line}) == 1:
                return set(line)
        return set()

    def full(self):
        return EMPTY not in self.cells

    def terminal(self):
        return self.winner() is not None or self.full()

    def key(self):
        return "".join(self.cells)


class Agent:
    kind = "Agent"

    def __init__(self, name=None):
        self.name = name or self.kind
        self.mark = None
        self.nodes = 0
        self.last_move = None
        self.last_time = 0.0

    def start_game(self, mark):
        self.mark = mark
        self.nodes = 0
        self.last_move = None
        self.last_time = 0.0

    def choose(self, board):
        raise NotImplementedError

    def move(self, board):
        started = time.perf_counter()
        self.nodes = 0
        chosen = self.choose(board.copy())
        self.last_time = time.perf_counter() - started
        self.last_move = chosen
        return chosen

    def end_game(self, result):
        return None

    def parameters(self):
        return {
            "type": self.kind,
            "nodes": self.nodes,
            "time": f"{self.last_time * 1000:.1f}ms",
        }


class HumanAgent(Agent):
    kind = "Human"

    def choose(self, board):
        while True:
            try:
                value = input(f"  {self.name} ({self.mark}) move [A1-C3 or 1-9]: ")
            except EOFError as error:
                raise KeyboardInterrupt from error
            move = parse_move(value)
            if move is None:
                print(color("  Use a square such as B2 or 5.", YELLOW))
            elif move not in board.moves():
                print(color("  That square is already occupied.", YELLOW))
            else:
                return move

    def parameters(self):
        return {"type": self.kind, "input": "A1-C3"}


class RandomAgent(Agent):
    kind = "Random"

    def choose(self, board):
        self.nodes = 1
        return random.choice(board.moves())


class TacticalAgent(Agent):
    kind = "Tactical"

    def choose(self, board):
        moves = board.moves()
        opponent = "O" if self.mark == "X" else "X"
        for mark in (self.mark, opponent):
            for move in moves:
                board.play(move, mark)
                won = board.winner() == mark
                board.undo(move)
                self.nodes += 1
                if won:
                    return move
        if 4 in moves:
            return 4
        corners = [move for move in (0, 2, 6, 8) if move in moves]
        return random.choice(corners or moves)


def terminal_score(board, mark, depth):
    winner = board.winner()
    if winner == mark:
        return 10 - depth
    if winner is not None:
        return depth - 10
    return 0


class MinimaxAgent(Agent):
    kind = "Minimax"

    def search(self, board, turn, depth):
        self.nodes += 1
        if board.terminal():
            return terminal_score(board, self.mark, depth)
        scores = []
        for move in board.moves():
            board.play(move, turn)
            scores.append(self.search(board, "O" if turn == "X" else "X", depth + 1))
            board.undo(move)
        return max(scores) if turn == self.mark else min(scores)

    def choose(self, board):
        opponent = "O" if self.mark == "X" else "X"
        scored = []
        for move in board.moves():
            board.play(move, self.mark)
            scored.append((self.search(board, opponent, 1), move))
            board.undo(move)
        best = max(score for score, _ in scored)
        return random.choice([move for score, move in scored if score == best])


class AlphaBetaAgent(Agent):
    kind = "Alpha-Beta"

    def search(self, board, turn, depth, alpha, beta):
        self.nodes += 1
        if board.terminal():
            return terminal_score(board, self.mark, depth)
        maximizing = turn == self.mark
        value = -math.inf if maximizing else math.inf
        for move in board.moves():
            board.play(move, turn)
            score = self.search(
                board, "O" if turn == "X" else "X", depth + 1, alpha, beta
            )
            board.undo(move)
            if maximizing:
                value = max(value, score)
                alpha = max(alpha, value)
            else:
                value = min(value, score)
                beta = min(beta, value)
            if beta <= alpha:
                break
        return value

    def choose(self, board):
        opponent = "O" if self.mark == "X" else "X"
        scored = []
        for move in board.moves():
            board.play(move, self.mark)
            score = self.search(board, opponent, 1, -math.inf, math.inf)
            board.undo(move)
            scored.append((score, move))
        best = max(score for score, _ in scored)
        return random.choice([move for score, move in scored if score == best])


class ExpectimaxAgent(Agent):
    kind = "Expectimax"

    def search(self, board, turn, depth):
        self.nodes += 1
        if board.terminal():
            return terminal_score(board, self.mark, depth)
        scores = []
        for move in board.moves():
            board.play(move, turn)
            scores.append(self.search(board, "O" if turn == "X" else "X", depth + 1))
            board.undo(move)
        return max(scores) if turn == self.mark else sum(scores) / len(scores)

    def choose(self, board):
        opponent = "O" if self.mark == "X" else "X"
        scored = []
        for move in board.moves():
            board.play(move, self.mark)
            scored.append((self.search(board, opponent, 1), move))
            board.undo(move)
        best = max(score for score, _ in scored)
        return random.choice(
            [move for score, move in scored if abs(score - best) < 1e-9]
        )


class QLearningAgent(Agent):
    kind = "Q-Learning"

    def __init__(
        self, name=None, alpha=0.35, gamma=0.95, epsilon=0.18, decay=0.995, floor=0.02
    ):
        super().__init__(name)
        self.alpha, self.gamma, self.epsilon = alpha, gamma, epsilon
        self.decay, self.floor = decay, floor
        self.q = defaultdict(float)
        self.pending = None
        self.games = 0
        self.updates = 0
        self.last_delta = 0.0

    def start_game(self, mark):
        super().start_game(mark)
        self.pending = None

    def values(self, board):
        return {move: self.q[(board.key(), self.mark, move)] for move in board.moves()}

    def update(self, state, action, target):
        key = (state, self.mark, action)
        old = self.q[key]
        self.last_delta = self.alpha * (target - old)
        self.q[key] = old + self.last_delta
        self.updates += 1

    def choose(self, board):
        if self.pending is not None:
            state, action = self.pending
            self.update(
                state,
                action,
                self.gamma * max(self.values(board).values(), default=0.0),
            )
        values = self.values(board)
        self.nodes = len(values)
        if random.random() < self.epsilon:
            move = random.choice(list(values))
        else:
            best = max(values.values())
            move = random.choice(
                [choice for choice, value in values.items() if value == best]
            )
        self.pending = (board.key(), move)
        return move

    def end_game(self, result):
        if self.pending is not None:
            reward = 1.0 if result == "win" else -1.0 if result == "loss" else 0.15
            self.update(*self.pending, reward)
        self.pending = None
        self.games += 1
        self.epsilon = max(self.floor, self.epsilon * self.decay)

    def parameters(self):
        return {
            "type": self.kind,
            "alpha": f"{self.alpha:.2f}",
            "gamma": f"{self.gamma:.2f}",
            "epsilon": f"{self.epsilon:.3f}",
            "games": self.games,
            "states": len(self.q),
            "last ΔQ": f"{self.last_delta:+.3f}",
        }


AGENT_TYPES = {
    "human": HumanAgent,
    "random": RandomAgent,
    "tactical": TacticalAgent,
    "minimax": MinimaxAgent,
    "alphabeta": AlphaBetaAgent,
    "expectimax": ExpectimaxAgent,
    "qlearning": QLearningAgent,
}


class Scoreboard:
    def __init__(self, players):
        self.wins = {player: 0 for player in players}
        self.draws = 0
        self.rounds = 0

    def record(self, winner):
        self.rounds += 1
        if winner is None:
            self.draws += 1
        else:
            self.wins[winner] += 1

    def line(self, players):
        return f"{players[0].name} {self.wins[players[0]]}  ·  draws {self.draws}  ·  {self.wins[players[1]]} {players[1].name}"


class Display:
    def __init__(self, enabled=True):
        self.enabled = enabled
        self.ansi = enabled and sys.stdout.isatty()

    def clear(self):
        if self.ansi:
            print("\033[2J\033[H", end="")

    def panel(self, title, values, tint=CYAN):
        body = "  ".join(f"{key}: {value}" for key, value in values.items())
        width = max(len(title) + 6, len(body) + 4, 36)
        print(
            color(
                f"╭─ {title} " + "─" * (width - len(title) - 5) + "╮", tint, self.ansi
            )
        )
        print(f"│ {body:<{width - 4}} │")
        print(color("╰" + "─" * (width - 2) + "╯", tint, self.ansi))

    def board(self, board, players, turn, scores, message=None):
        if not self.enabled:
            return
        self.clear()
        print(color("\n  TIC · TAC · TOE", BOLD + CYAN, self.ansi))
        round_number = scores.rounds if message else scores.rounds + 1
        print(f"  {scores.line(players)}   round {round_number}")
        print(
            f"  {players[0].name} {color('X', BLUE, self.ansi)}  vs  {color('O', PINK, self.ansi)} {players[1].name}\n"
        )
        winning = board.winning_line()
        for row in range(3):
            rendered = []
            for col in range(3):
                index = row * 3 + col
                value = board.cells[index]
                if value == EMPTY:
                    cell = color(move_name(index), DIM, self.ansi)
                else:
                    tint = GREEN if index in winning else BLUE if value == "X" else PINK
                    cell = color(f" {value}", BOLD + tint, self.ansi)
                rendered.append(cell)
            print("       " + "  │  ".join(rendered))
            if row < 2:
                print("      ─────┼──────┼─────")
        print()
        if message:
            print(color(f"  {message}\n", YELLOW, self.ansi))
        for player in players:
            self.panel(
                f"{player.name} · {player.mark}",
                player.parameters(),
                BLUE if player.mark == "X" else PINK,
            )
        if turn:
            print(f"\n  Turn: {color(turn.name, BOLD, self.ansi)} ({turn.mark})")


def play_game(players, scores, display, pause=0.0):
    board = Board()
    for mark, player in zip(MARKS, players):
        player.start_game(mark)
    turn_index = 0
    while not board.terminal():
        player = players[turn_index]
        display.board(board, players, player, scores)
        move = player.move(board)
        if not board.play(move, player.mark):
            raise RuntimeError(f"{player.name} returned illegal move {move}")
        turn_index = 1 - turn_index
        if pause and not isinstance(player, HumanAgent):
            time.sleep(pause)
    winner_mark = board.winner()
    winner = next((player for player in players if player.mark == winner_mark), None)
    for player in players:
        player.end_game(
            "draw" if winner is None else "win" if player is winner else "loss"
        )
    scores.record(winner)
    message = (
        "Draw — excellent mutual obstruction."
        if winner is None
        else f"{winner.name} wins as {winner.mark}!"
    )
    display.board(board, players, None, scores, message)
    return winner


def play_match(player_a, player_b, rounds=0, display=True, pause=0.0):
    original = [player_a, player_b]
    scores = Scoreboard(original)
    screen = Display(display)
    played = 0
    while rounds == 0 or played < rounds:
        players = original if played % 2 == 0 else original[::-1]
        play_game(players, scores, screen, pause)
        played += 1
        if rounds == 0:
            try:
                answer = (
                    input("  Enter: next round   M: menu   Q: quit  ").strip().lower()
                )
            except EOFError:
                break
            if answer in {"m", "menu"}:
                break
            if answer in {"q", "quit"}:
                raise KeyboardInterrupt
    return scores


def pretrain(agent, episodes=2500):
    opponent = RandomAgent("Training Bot")
    screen = Display(False)
    scores = Scoreboard([agent, opponent])
    for episode in range(episodes):
        players = [agent, opponent] if episode % 2 == 0 else [opponent, agent]
        play_game(players, scores, screen)
    return scores


def tournament(agent_names, games, seed=None):
    if seed is not None:
        random.seed(seed)
    agents = [make_agent(name, AGENT_TYPES[name].kind) for name in agent_names]
    for agent in agents:
        if isinstance(agent, QLearningAgent):
            pretrain(agent, max(1000, games * 5))
    table = {agent.name: {"W": 0, "D": 0, "L": 0, "Pts": 0} for agent in agents}
    for i, first in enumerate(agents):
        for second in agents[i + 1 :]:
            scores = play_match(first, second, games, False)
            first_wins, second_wins = scores.wins[first], scores.wins[second]
            table[first.name]["W"] += first_wins
            table[first.name]["D"] += scores.draws
            table[first.name]["L"] += second_wins
            table[second.name]["W"] += second_wins
            table[second.name]["D"] += scores.draws
            table[second.name]["L"] += first_wins
    for row in table.values():
        row["Pts"] = row["W"] * 3 + row["D"]
    print("\n  AGENT TOURNAMENT")
    print("  " + "─" * 54)
    print(f"  {'Agent':<20}{'W':>7}{'D':>7}{'L':>7}{'Points':>10}")
    print("  " + "─" * 54)
    ranking = sorted(
        table.items(), key=lambda item: (-item[1]["Pts"], -item[1]["W"], item[0])
    )
    for name, row in ranking:
        print(f"  {name:<20}{row['W']:>7}{row['D']:>7}{row['L']:>7}{row['Pts']:>10}")
    print("  " + "─" * 54 + "\n")
    return table


def make_agent(kind, name=None):
    key = kind.lower().replace("-", "").replace("_", "")
    if key not in AGENT_TYPES:
        raise ValueError(f"Unknown player type: {kind}")
    return AGENT_TYPES[key](name)


def choose_agent(label, allow_human=True):
    choices = list(AGENT_TYPES)
    if not allow_human:
        choices.remove("human")
    print(f"\n  Choose {label}:")
    for number, name in enumerate(choices, 1):
        title = (
            name.replace("alphabeta", "alpha-beta")
            .replace("qlearning", "Q-learning")
            .title()
        )
        print(f"  {number}. {title}")
    while True:
        value = input("  Selection: ").strip()
        if value.isdigit() and 1 <= int(value) <= len(choices):
            kind = choices[int(value) - 1]
            default = "Player" if kind == "human" else AGENT_TYPES[kind].kind
            name = input(f"  Name [{default}]: ").strip() or default
            agent = make_agent(kind, name)
            if isinstance(agent, QLearningAgent):
                print("  Training Q-learning agent for 2,500 warm-up games...")
                pretrain(agent)
            return agent
        print("  Pick one of the listed numbers.")


def interactive():
    while True:
        print(color("\n  TIC · TAC · TOE LAB", BOLD + CYAN, sys.stdout.isatty()))
        print("  1. Two players")
        print("  2. Play an agent")
        print("  3. Watch two agents")
        print("  4. Run agent tournament")
        print("  5. Quit")
        choice = input("  Selection: ").strip()
        if choice == "1":
            first = HumanAgent(
                input("  Player one name [Player 1]: ").strip() or "Player 1"
            )
            second = HumanAgent(
                input("  Player two name [Player 2]: ").strip() or "Player 2"
            )
            play_match(first, second)
        elif choice == "2":
            human = HumanAgent(input("  Your name [Player]: ").strip() or "Player")
            opponent = choose_agent("opponent", False)
            first = input("  Play first? [Y/n]: ").strip().lower() != "n"
            play_match(human, opponent) if first else play_match(opponent, human)
        elif choice == "3":
            play_match(
                choose_agent("agent one", False),
                choose_agent("agent two", False),
                pause=0.35,
            )
        elif choice == "4":
            tournament([name for name in AGENT_TYPES if name != "human"], 20)
        elif choice in {"5", "q", "quit"}:
            return
        else:
            print(color("  Pick 1-5.", YELLOW, sys.stdout.isatty()))


def build_parser():
    parser = argparse.ArgumentParser(description="Terminal Tic-Tac-Toe and agent lab")
    parser.add_argument("--p1", choices=AGENT_TYPES, help="first player type")
    parser.add_argument("--p2", choices=AGENT_TYPES, help="second player type")
    parser.add_argument("--rounds", type=int, default=10, help="automated match rounds")
    parser.add_argument(
        "--tournament", action="store_true", help="compare all computer agents"
    )
    parser.add_argument(
        "--games", type=int, default=20, help="games per tournament pairing"
    )
    parser.add_argument("--seed", type=int, help="random seed")
    parser.add_argument("--show", action="store_true", help="show every automated move")
    return parser


def main():
    args = build_parser().parse_args()
    if args.seed is not None:
        random.seed(args.seed)
    if args.tournament:
        tournament(
            [name for name in AGENT_TYPES if name != "human"], args.games, args.seed
        )
        return
    if args.p1 or args.p2:
        if not args.p1 or not args.p2:
            raise SystemExit("--p1 and --p2 must be used together")
        first, second = make_agent(args.p1, "Player 1"), make_agent(args.p2, "Player 2")
        if isinstance(first, QLearningAgent):
            pretrain(first)
        if isinstance(second, QLearningAgent):
            pretrain(second)
        scores = play_match(
            first, second, max(1, args.rounds), args.show, 0.2 if args.show else 0.0
        )
        print(scores.line([first, second]))
        return
    interactive()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n  Thanks for playing.\n")
