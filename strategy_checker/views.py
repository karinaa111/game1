from django.shortcuts import render

# ── Mappings ──────────────────────────────────────────────────────
SHAPE_SCORE = {'X': 1, 'Y': 2, 'Z': 3}  # Rock=1, Paper=2, Scissors=3

SHAPE_NAME = {
    'A': 'Rock', 'B': 'Paper', 'C': 'Scissors',
    'X': 'Rock', 'Y': 'Paper', 'Z': 'Scissors',
}

EMOJI = {
    'Rock': '🪨', 'Paper': '📄', 'Scissors': '✂️',
}

# outcome: (opponent, you) -> outcome score
OUTCOME_SCORE = {
    ('A', 'X'): 3,  # Rock vs Rock = draw
    ('A', 'Y'): 6,  # Rock vs Paper = win
    ('A', 'Z'): 0,  # Rock vs Scissors = loss
    ('B', 'X'): 0,  # Paper vs Rock = loss
    ('B', 'Y'): 3,  # Paper vs Paper = draw
    ('B', 'Z'): 6,  # Paper vs Scissors = win
    ('C', 'X'): 6,  # Scissors vs Rock = win
    ('C', 'Y'): 0,  # Scissors vs Paper = loss
    ('C', 'Z'): 3,  # Scissors vs Scissors = draw
}

OUTCOME_LABEL = {0: 'Loss', 3: 'Draw', 6: 'Win'}
OUTCOME_CSS   = {0: 'loss', 3: 'draw', 6: 'win'}


# ── Core logic ────────────────────────────────────────────────────

def parse_rounds(puzzle_input: str) -> list[tuple[str, str]]:
    rounds = []
    for line in puzzle_input.strip().splitlines():
        parts = line.strip().split()
        if len(parts) == 2:
            rounds.append((parts[0], parts[1]))
    return rounds


def score_round(opponent: str, you: str) -> dict:
    shape   = SHAPE_SCORE[you]
    outcome = OUTCOME_SCORE[(opponent, you)]
    return {
        'opponent':      opponent,
        'you':           you,
        'opp_name':      SHAPE_NAME[opponent],
        'you_name':      SHAPE_NAME[you],
        'opp_emoji':     EMOJI[SHAPE_NAME[opponent]],
        'you_emoji':     EMOJI[SHAPE_NAME[you]],
        'shape_score':   shape,
        'outcome_score': outcome,
        'total':         shape + outcome,
        'outcome_label': OUTCOME_LABEL[outcome],
        'outcome_css':   OUTCOME_CSS[outcome],
    }


def calculate_total_score(rounds: list[tuple[str, str]]) -> int:
    return sum(score_round(o, y)['total'] for o, y in rounds)


# ── Stats helpers ─────────────────────────────────────────────────

def build_stats(scored: list[dict]) -> dict:
    wins   = sum(1 for r in scored if r['outcome_score'] == 6)
    draws  = sum(1 for r in scored if r['outcome_score'] == 3)
    losses = sum(1 for r in scored if r['outcome_score'] == 0)
    return {
        'total_rounds': len(scored),
        'wins':   wins,
        'draws':  draws,
        'losses': losses,
        'win_pct': round(wins / len(scored) * 100, 1) if scored else 0,
    }


# ── Default example ───────────────────────────────────────────────

DEFAULT_INPUT = "A Y\nB X\nC Z"


# ── View ──────────────────────────────────────────────────────────

def index(request):
    context = {'puzzle_input': DEFAULT_INPUT}

    if request.method == 'POST':
        raw = request.POST.get('puzzle_input', '').strip()
        context['puzzle_input'] = raw

        try:
            rounds = parse_rounds(raw)
            if not rounds:
                raise ValueError("No valid rounds found.")

            scored      = [score_round(o, y) for o, y in rounds]
            total_score = sum(r['total'] for r in scored)
            stats       = build_stats(scored)

            # Show only first 50 rounds in table to keep page manageable
            context.update({
                'scored':      scored[:50],
                'total_rounds_shown': len(scored[:50]),
                'total_score': total_score,
                'stats':       stats,
            })

        except Exception as e:
            context['error'] = f'Error: {e}'

    return render(request, 'strategy_checker/index.html', context)
