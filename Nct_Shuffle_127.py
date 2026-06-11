# Project 12 - Neo Shuffle 127
# Fun Fact---> This game is my longest game so far with 667 lines of code!!!!💚😆💚😆
import turtle, random, copy

#=======================
# SCREEN
#=======================
screen = turtle.Screen()
screen.title("💚💚Neo Shuffle 127💚💚")
screen.setup(width=1000, height=700)
screen.bgcolor("#1e1e1e")
screen.tracer(0)   # we'll manually update for smooth redraws

#------------- Turtle for Cards --------------
card_turtle = turtle.Turtle()
card_turtle.hideturtle()
card_turtle.penup()
card_turtle.speed(0)

#------------- Turtle for scores and turn indicator -----------
player_score_turtle = turtle.Turtle()
cpu_score_turtle    = turtle.Turtle()
turn_turtle         = turtle.Turtle()

for t in [player_score_turtle, cpu_score_turtle, turn_turtle]:
    t.hideturtle()
    t.penup()
    t.pencolor("white")

#=======================
# GAME VARIABLES
#=======================
player_points = 0
cpu_points = 0
player_turn = True
target_points = 127
game_over = False

#------------ Combo & Tracking -------------------
last_point_card_name = None     # track last point card played (for Haechan Heatwave + Mark Momentum)
last_player_who_played = None   # "player" or "CPU"
combo_chain = []                #track last few action names for 3-card combo Nct Dojaejung

#------------ Protection / skip flags (counts) -------------
player_protect_turns = 0
cpu_protect_turns = 0
skip_player_turn = False
skip_cpu_turn = False

#=======================
# CARDS (templates)
#=======================
point_cards_template = [
    {"name": "Taeyoung Tactic", "points": 3},
    {"name": "Mark Momentum", "points": 17},
    {"name": "Johnny Jackpot", "points": 27},
    {"name": "Yuta Whirl", "points": 1},
    {"name": "Haechan Heatwave", "points": 5}
]

action_cards_template = [
    {"name": "Riku Shake", "effect": "swap"},   # swap a random card with opponent
    {"name": "Jaehyun Juggle", "effect": "steal"}, # steal a random card from opponent
    {"name": "Ten Timing", "effect": "double_penalty"},  # double own points, then -13 and drop random card
    {"name": "Renjun Rendering", "effect": "block"}, # skip opponent turn
    {"name": "Jungwoo Jolt", "effect": "swap_points"}, #  swap total points
    {"name": "Doyoung Defense", "effect": "protect"}, # protect for 1 turn
    {"name": "Winwin Wonder", "effect": "draw_extra"}, # draw 2 cards immediately
    {"name": "Jeno Jaundice", "effect": "revenge"} # adds up total points, divides them into two and rounds it, then skips opponent's turn and takes one of their cards
]

# build the working deck (deep copy to avoid mutating templates)
def make_fresh_deck():
    deck = []
    for c in point_cards_template + action_cards_template:
        deck.append(copy.deepcopy(c))
    random.shuffle(deck)
    return deck

Da_deck = make_fresh_deck()
discard_pile = []

#-----------Player & CPU hands-----------------
Player_hand = []
CPU_hand = []

def draw_cards(hand, n=1):
    global Da_deck, discard_pile
    for _ in range(n):
        # If deck empty, reshuffle discard pile into deck (if available)
        if not Da_deck:
            if discard_pile:
                Da_deck = discard_pile[:]
                random.shuffle(Da_deck)
                discard_pile.clear()
            else:
                Da_deck = make_fresh_deck()
        hand.append(Da_deck.pop())

# initial draw
for _ in range(4):
    draw_cards(Player_hand, 1)
    draw_cards(CPU_hand, 1)

#=======================
# CARD SETTINGS
#=======================
#------Layout constats and UI functions----------
Card_width = 130
Card_height = 170
SPACING = 20

#-----Play area constant (must match draw_center_area)------
PLAY_RECT_X = -70
PLAY_RECT_Y = -20
PLAY_RECT_W = 140
PLAY_RECT_H = 80
PLAY_CENTER_X = PLAY_RECT_X + PLAY_RECT_W / 2
PLAY_CENTER_Y = PLAY_RECT_Y + PLAY_RECT_H / 2

#--------Animation / fake-drag state------
moving_card = None # dict or None
ANIM_STEPS = 18
ANIM_DELAY = 15 #milliseconds between frames

#=======================
# UPDATE SCORES
#=======================
def update_scores():
    player_score_turtle.clear()
    cpu_score_turtle.clear()

    # move scores higher so CPU cards don't overlap
    player_score_turtle.goto(-300, 310)
    player_score_turtle.pencolor("white")
    player_score_turtle.write(f"💚 Player: {player_points}", font=("Arial", 18, "bold"))

    cpu_score_turtle.goto(150, 310)
    cpu_score_turtle.pencolor("white")
    cpu_score_turtle.write(f"🤖 CPU: {cpu_points}", font=("Arial", 18, "bold"))
#=======================
# TURN INDICATOR
#=======================
def update_turn_label():
    turn_turtle.clear()
    turn_turtle.goto(0, 230)
    turn_turtle.pencolor("white")
    if player_turn:
        turn_turtle.write("✅ YOUR TURN!", align="center", font=("Arial", 18, "bold"))
    else:
        turn_turtle.write("❌ CPU TURN....", align="center", font=("Arial", 18, "bold"))

#=======================
# DRAW CPU HAND (face down)
#=======================
def draw_cpu_hand():
    Total_cards = len(CPU_hand)
    if Total_cards == 0:
        return
    total_width = Total_cards * Card_width + (Total_cards - 1) * SPACING
    start_x       = -total_width / 2
    hand_y        = 150

    for n in range(Total_cards):
        card_x = start_x + n * (Card_width + SPACING)
        card_turtle.goto(card_x, hand_y)
        card_turtle.pendown()
        card_turtle.fillcolor("#228B22")    # dark green face-down
        card_turtle.begin_fill()
        for _ in range(2):
            card_turtle.forward(Card_width)
            card_turtle.left(90)
            card_turtle.forward(Card_height)
            card_turtle.left(90)
        card_turtle.end_fill()
        card_turtle.penup()
        # small CPU card back decoration
        card_turtle.goto(card_x + Card_width / 2, hand_y + Card_height / 2 -10)
        card_turtle.pencolor("white")
        card_turtle.write("CPU", align="center", font=("Arial", 10, "bold"))

#=======================
# DRAW DECK / PLAY AREA
#=======================
def draw_center_area():
    # draws rectangle and centers the text inside it
    rect_x = PLAY_RECT_X
    rect_y = PLAY_RECT_Y
    rect_w = PLAY_RECT_W
    rect_h = PLAY_RECT_H

    card_turtle.goto(rect_x, rect_y)
    card_turtle.pendown()
    card_turtle.fillcolor("#333333")
    card_turtle.begin_fill()
    
    for _ in range(2):
        card_turtle.forward(rect_w)
        card_turtle.left(90)
        card_turtle.forward(rect_h)
        card_turtle.left(90)
    card_turtle.end_fill()
    card_turtle.penup()
    #----------centered text-------------
    text_x = rect_x + rect_w / 2
    text_y = rect_y + rect_h / 2 - 8
    card_turtle.goto(text_x, text_y)
    card_turtle.pencolor("white")
    card_turtle.write("Deck / Play Area", align="center", font=("Arial", 12, "bold"))

#=======================
# DRAW PLAYER HAND
#=======================
def draw_player_hand():
    Total_cards = len(Player_hand)
    total_width = Total_cards * Card_width + (Total_cards - 1) * SPACING
    start_x = -total_width / 2
    hand_y = -250

    for n, card in enumerate(Player_hand):
        # skip drawing original slot for the moving card
        if moving_card and moving_card.get("index") == n:
            continue
        card_x = start_x + n * (Card_width + SPACING)
        card_turtle.goto(card_x, hand_y)
        card_turtle.pendown()
        card_turtle.fillcolor("#39FF14")  #NEO GREEN💚
        card_turtle.begin_fill()
        for _ in range(2):
            card_turtle.forward(Card_width)
            card_turtle.left(90)
            card_turtle.forward(Card_height)
            card_turtle.left(90)
        card_turtle.end_fill()
        card_turtle.penup()

        #write card name (wrap if necessary by truncating)
        card_turtle.goto(card_x + Card_width / 2, hand_y + Card_height / 2)
        card_turtle.pencolor("black")
        name = card.get("name", "Card")
        if len(name) > 18:
            name = name[:18] + "..."
        card_turtle.write(name, align="center", font=("Arial", 10, "bold"))
    
    # if a moving card exists, draw it on top (slightly larger)
    if moving_card:
        idx = moving_card["index"]
        if 0 <= idx < len(Player_hand):
            card = Player_hand[idx]
            cx = moving_card["cur_x"]
            cy = moving_card["cur_y"]
            lift = 8
            w = Card_width + 8
            h = Card_height + 12

            card_turtle.goto(cx, cy + lift)
            card_turtle.pendown()
            card_turtle.fillcolor("#39FF14")
            card_turtle.begin_fill()
            for _ in range(2):
                card_turtle.forward(w)
                card_turtle.left(90)
                card_turtle.forward(h)
                card_turtle.left(90)
            card_turtle.end_fill()
            card_turtle.penup()

            # write card name centered on the moving card
            card_turtle.goto(cx + w/2, cy + h/2 + lift - 8)
            card_turtle.pencolor("black")
            name = card.get("name", "Card")
            if len(name) > 18:
                name = name[:18] + "..."
            card_turtle.write(name, align="center", font=("Arial", 10, "bold"))

def draw_board():
    card_turtle.clear()
    draw_cpu_hand()
    draw_center_area()
    draw_player_hand()
    update_scores()
    update_turn_label()
    screen.update()
#=======================
# WIN CHECK
#=======================
def check_win():
    global player_points, cpu_points, game_over
    if player_points == target_points:
        announce_winner("💚 YOU WIN!!")
        game_over = True
    elif cpu_points == target_points:
        announce_winner("CPU WINS!!! 💀")
        game_over = True
    elif player_points > target_points:
        player_points -= target_points
        update_scores()
    elif cpu_points > target_points:
        cpu_points -= target_points
        update_scores()

def announce_winner(text):
    turn_turtle.clear()
    turn_turtle.goto(0, 0)
    turn_turtle.pencolor("white")
    turn_turtle.write(text, align="center", font=("Arial", 28, "bold"))
    screen.update()

#=======================
# ENSURE CARDS, COMBOS, AND ACTION CARDS
#=======================
# helper: ensure a player has N cards (if hand empty draw 3)
def ensure_hand_size(hand, player_name):
    if len(hand) == 0:
        draw_cards(hand, 3)
# helper: apply Heatwave+Momentum penalty when two happen consecutively
def maybe_heatwave_momentum_penalty(card_name, owner):
    global last_point_card_name, last_player_who_played, player_points, cpu_points
    pair = {"Haechan Heatwave", "Mark Momentum"}  # tuple for Haechan and Mark cards
    if card_name in pair and last_point_card_name in pair and last_point_card_name != card_name:
        # last player to play loses half their points (the current owner is the "last" player)
        if owner == "player":
            player_points = int(round(player_points / 2.0))
        else:
            cpu_points = int(round(cpu_points / 2.0))
    last_point_card_name = card_name
    last_player_who_played = owner

# helper: check 3-card combo for Jaehyun, Doyoung, Jungwoo
def maybe_three_card_combo(owner):
    global combo_chain, player_points, cpu_points
    combo_set = {"Jaehyun Juggle", "Doyoung Defense", "Jungwoo Jolt"}  # tuple for Dojaejung trio
    if len(combo_chain) >= 3:
        last3 = combo_chain[-3:]
        if set(last3) == combo_set:
            # last player to play gets + 48
            if owner == "player":
                player_points += 48
            else:
                cpu_points += 48
            combo_chain.clear()  #reset after awarding
# main action handler
def handle_action_card(card, owner):    # for all of the action cards; bunch of conditional strings and statements for different effects DO NOT change these!
    global player_points, cpu_points
    global player_protect_turns, cpu_protect_turns
    global skip_player_turn, skip_cpu_turn, combo_chain

    # add to combo chain for relevant cards
    if card["name"] in {"Jaehyun Juggle", "Doyoung Defense", "Jungwoo Jolt"}:
        combo_chain.append(card["name"])
        if len(combo_chain) > 6:
            combo_chain.pop(0)
    
    else:
        # non-related card clears nothing, we still keep chain rolling
        combo_chain.append(card["name"])
        if len(combo_chain) > 6:
            combo_chain.pop(0)

    # If opponent is protected, some effects will be blocked. We'll check per-effect.
    opponent_protected = (cpu_protect_turns > 0) if owner == "player" else (player_protect_turns > 0)

    effect = card.get("effect", "")

    # Riku Shake: swap a random card between hands
    if effect == "swap":
        if Player_hand and CPU_hand:
            p_card = random.choice(Player_hand)
            c_card = random.choice(CPU_hand)
            Player_hand.remove(p_card)
            CPU_hand.remove(c_card)
            Player_hand.append(c_card)
            CPU_hand.append(p_card)
    # Jaehyun Juggle: steal random card from opponent
    elif effect == "steal":
        if opponent_protected:
            # blocked
            if owner == "player":
                cpu_protect_turns -= 1
            else:
                player_protect_turns -= 1
            return
        if owner == "player" and CPU_hand:
            stolen = random.choice(CPU_hand)
            CPU_hand.remove(stolen)
            Player_hand.append(stolen)
        elif owner == "cpu" and Player_hand:
            stolen = random.choice(Player_hand)
            Player_hand.remove(stolen)
            CPU_hand.append(stolen)
    
    # Ten Timing: double owner's total points, then lose 13 points and drop a random card
    elif effect == "double_penalty":
        if owner == "player":
            player_points *= 2
            player_points = max(0, player_points - 13)
            if Player_hand:
                Player_hand.pop(random.randrange(len(Player_hand)))
        else:
            cpu_points *= 2
            cpu_points = max(0, cpu_points - 13)
            if CPU_hand:
                CPU_hand.pop(random.randrange(len(CPU_hand)))
    
    # Renjun Rendering: skip opponent's next turn
    elif effect in ("skip", "block"):
        if owner == "player":
            skip_cpu_turn = True
        else:
            skip_player_turn = True
    
    # Jungwoo Jolt: swap total points
    elif effect == "swap_points":
        player_points, cpu_points = cpu_points, player_points
    
    # Doyoung Defense: protect owner for 1 effect/turn
    elif effect == "protect":
        if owner == "player":
            player_protect_turns = 1
        else:
            cpu_protect_turns = 1
    
    # Winwin Wonder: draw 2 cards immediately
    elif effect == "draw_extra":
        if owner == "player":
            draw_cards(Player_hand, 2)
        else:
            draw_cards(CPU_hand, 2)
    
    #Jeno Jaundice: adds total points, divides, then punishes opponent
    elif effect == "revenge":
        # shared final score = round((player + cpu) / 2)
        combined = player_points + cpu_points
        final_score = round(combined / 2)

        # apply shared score
        player_points = final_score
        cpu_points = final_score

        # skip opponent's turn
        if owner == "player":
            skip_cpu_turn = True
        else:
            skip_player_turn = True

        # opponent loses a random card
        if owner == "player" and CPU_hand:
            CPU_hand.pop(random.randrange(len(CPU_hand)))
        elif owner == "cpu" and Player_hand:
            Player_hand.pop(random.randrange(len(Player_hand)))

# after processing, run combo checks for point-card combos or 3-card combos
# (point-card penalty handled elsewhere when a point card is played)
#=======================
# PLAYER ACTION
#=======================
def player_action(card_index):
    global player_points, player_turn, game_over
    global moving_card, last_point_card_name, last_player_who_played
    global player_protect_turns, cpu_protect_turns

    if game_over:
        return

    #safety: ensure index valid (animation took snahpshot index)
    if card_index < 0 or card_index >= len(Player_hand):
        return
    
    card = Player_hand.pop(card_index)
    discard_pile.append(card)

    # If it's a point card:
    if "points" in card:
        player_points += card["points"]
        # Haechan Heatwave + Mark Momentum penalty check (consecutive point-card pair)
        maybe_heatwave_momentum_penalty(card["name"], "player")
    else:
        #action card effect: but if CPU is protected, some actions are blocked within handler
        handle_action_card(card, "player")
    
    # After playing, run 3-card combo check (the last actor is player)
    maybe_three_card_combo("player")

    # if player used protect to block something earlier, protection counts decrement in opponent's actions
    # End player turn ---> CPU turn (unless skip flag)
    draw_board()
    update_scores()
    check_win()

    # auto-refill if player's hand empty
    ensure_hand_size(Player_hand, "player")

    if not game_over:
        player_turn = False
        update_turn_label()
        # CPU acts a small delay;  if skip_cpu_turn is true, skip one CPU action
        screen.ontimer(cpu_action, 800)

#=======================
# CPU ACTION
#=======================
def cpu_action():
    global cpu_points, player_turn
    global skip_cpu_turn, skip_player_turn, cpu_protect_turns, player_protect_turns

    if game_over:
        return

    # check skip for CPU
    if skip_cpu_turn:
        skip_cpu_turn = False
        # skipping consumes the CPU's turn; back to player
        player_turn = True
        update_turn_label()
        draw_board()
        return
    
    if not CPU_hand:
        ensure_hand_size(CPU_hand, "cpu")
    
    # simple CPU logic: prefer point cards a bit, sometimes use actions
    # choose random card
    idx = random.randrange(len(CPU_hand))
    card = CPU_hand.pop(idx)
    discard_pile.append(card)

    if "points" in card:
        cpu_points += card["points"]
        maybe_heatwave_momentum_penalty(card["name"], "cpu")
    else:
        handle_action_card(card, "cpu")
    
    maybe_three_card_combo("cpu")

    draw_board()
    update_scores()
    check_win()

    if not game_over:
        player_turn = True
        update_turn_label()

#=======================
# Fake-drag animation functions
#=======================
def start_move(card_index):
    global moving_card
    # compute start postition (match draw_player_hand coordinates)
    Total_cards = len(Player_hand)
    total_width = Total_cards * Card_width + max(0, (Total_cards - 1)) * SPACING
    start_x     = -total_width / 2
    hand_y      = -250

    card_x = start_x + card_index * (Card_width + SPACING)
    card_y = hand_y

    moving_card = {
        "index": card_index,
        "start_x": card_x,
        "start_y": card_y,
        "cur_x": card_x,
        "cur_y": card_y,
        "target_x": PLAY_CENTER_X - (Card_width / 2),
        "target_y": PLAY_CENTER_Y - (Card_height / 2),
        "steps_left": ANIM_STEPS,
        "returning": False
    }

    animate_move_step()

def is_inside_play_area(x, y):
    return (PLAY_RECT_X <= x <= PLAY_RECT_X + PLAY_RECT_W and
            PLAY_RECT_Y <= y <= PLAY_RECT_Y + PLAY_RECT_H)

def animate_move_step():
    global moving_card
    if not moving_card:
        return
    
    s = moving_card["steps_left"]
    if s <= 0:
        idx = moving_card["index"]
        cx = moving_card["cur_x"]
        cy = moving_card["cur_y"]
        # finished forward animation if inside play area ---> play; else return
        if not moving_card["returning"] and is_inside_play_area(cx + Card_width / 2, cy + Card_height / 2):
            moving_card = None
            draw_board()
            # call player_action shortly after to ensure drawing completes
            screen.ontimer(lambda idx=idx: player_action(idx), 60)
            return
        else:
            # if not already returning, set to return target
            if not moving_card["returning"]:
                moving_card["target_x"] = moving_card["start_x"]
                moving_card["target_y"] = moving_card["start_y"]
                moving_card["steps_left"] = ANIM_STEPS
                moving_card["returning"] = True
                animate_move_step()
                return
            else:
                #returning finished ---> clear
                moving_card = None
                draw_board()
                return
    
    tx = moving_card["target_x"]
    ty = moving_card["target_y"]
    cx = moving_card["cur_x"]
    cy = moving_card["cur_y"]

    step_x = (tx - cx) / s
    step_y = (ty - cy) / s

    moving_card["cur_x"] += step_x
    moving_card["cur_y"] += step_y
    moving_card["steps_left"] -= 1

    draw_board()
    screen.ontimer(animate_move_step, ANIM_DELAY)

#=======================
# CARD CLICK DETECTION --> starts fake-drag animation
#=======================
def card_clicked(x, y):
    global moving_card
    if not player_turn:
        return
    if moving_card:
        return
    
    Total_cards = len(Player_hand)

    # 🤗 FIX: auto-refill the player's empty hand BEFORE clicking
    if Total_cards == 0:
        ensure_hand_size(Player_hand, "player")  # auto-refill 3 cards
        draw_board()
        return
    
    total_width = Total_cards * Card_width + (Total_cards - 1) * SPACING
    start_x = -total_width / 2
    hand_y  = -250

    for p, card in enumerate(Player_hand):
        card_x = start_x + p * (Card_width + SPACING)
        # test top-left coordinate system (we draw cards using top-left corner)
        if card_x <= x <= card_x + Card_width and hand_y <= y <=hand_y + Card_height:
            start_move(p)
            break

#================================================== THE FINAL TOUCHES ===========================================================
##=======================
# Set-up click handler & start the game
#=======================
turtle.onscreenclick(card_clicked)

#=======================
# initial draw and UI
#=======================
draw_board()
update_scores()
update_turn_label()

#=======================
# start the turtle mainloop
#=======================
screen.mainloop()