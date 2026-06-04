import random
import tkinter as tk
from collections import deque
from tkinter import messagebox
import copy
import os
import time
    
start_time=None
game_active=False
def get_valid_moves(board,plyIdentity):
    moves=[]
    #print("hi")
    for r in range(rows):
        for c in range(cols):
            if board[r][c]=='0' or board[r][c][1]==plyIdentity:
                moves.append((r,c))
                #print(r,c)
    #random.shuffle(moves)
    return moves


def MiddleCellPrior(board):
    score = 0
    for r in range(rows):
        for c in range(cols):
            if board[r][c] != '0':
                count = int(board[r][c][0])
                if board[r][c][1] == 'B':
                    score += count * (1 + 0.3*getCM(r,c))  
                else:
                    score -= count * (1 + 0.3*getCM(r,c))
    return score
#this one prioritizes corner cells,thenn edge cells and then normal middle cells

def CornerFocused(board):
    score = 0
    for r in range(rows):
        for c in range(cols):
            if board[r][c] != '0':
                count = int(board[r][c][0])
                cm = getCM(r,c)
                
                # Base value + CM bonus (higher bonus for lower CM)
                cell_value = count * (1 + 0.5*(4 - cm))  # Reverse CM scaling
                
                if board[r][c][1] == 'B':
                    score += cell_value
                else:
                    score -= cell_value
    return score



#based on the counts of the number of orbs.Favor that board state where ai has more orbs than human
def orb_count_based(board):
    rs=0
    bs=0
    for r in range(rows):
        for c in range(cols):
            if board[r][c] != '0' and board[r][c][1]=='B':
                bs+=int(board[r][c][0])
            elif board[r][c] != '0' and board[r][c][1]=='R':
                rs+=int(board[r][c][0])
    return (bs-rs)



#here it gave high penalty for enemy threats.like if enemy about to explode.but if B about to expode give rewards
def h8 (board):
    #score = orb_count_based(board)
    score=0
    for r in range(rows):
        for c in range(cols):
            if board[r][c] != '0':
                count = int(board[r][c][0])
                cm = getCM(r,c)
                if count == cm - 1:  # About to explode
                    if board[r][c][-1] == 'B':
                        score += 10
                    else:
                        score -= 15  # Higher penalty for enemy threats
    return score
#it combines many possible factors.giving orb count 40% prob and etc
def h1(board):
    score=0
    bs=0
    rs=0
    score=orb_count_based(board)*40
    corners=[(0,0),(0,cols-1),(rows-1,0),(rows-1,cols-1)]
    for r,c in corners:
        if board[r][c]!='0':
            if board[r][c][1]=='B':
                score+=5 #as board[r][c][0] would be 1 for corner cases
            else:
                score-=5
    for r in range(rows):
        for c in range(cols):
            if board[r][c]!='0':
                count=int(board[r][c][0])
                cm=getCM(r,c)
                if count==cm-1:
                    if board[r][c][1] =='B':
                        score+=count+30
                    else:
                        score-=30
    return score



def h_capture_potential(board):
    score = 0
    for r in range(rows):
        for c in range(cols):
            cell = board[r][c]
            if cell == '0':
                continue
            count = int(cell[0])
            owner = cell[1]
            cm = getCM(r, c)

            if count == cm - 1:
                # It's about to explode — check for enemy neighbors
                for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols:
                        neighbor = board[nr][nc]
                        if neighbor != '0' and neighbor[1] != owner:
                            # enemy neighbor found — potential capture
                            if owner == 'B':
                                score += 3  # Reward Blue
                            else:
                                score -= 3  # Penalize if Red has such potential
    return score



def h7(board):
    score = 0
    for r in range(rows):
        for c in range(cols):
            cell = board[r][c]
            if cell == '0':
                continue
            count = int(cell[0])
            owner = cell[1]
            cm = getCM(r, c)
            if count == cm - 1:  # critical
                threat = 0
                for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols:
                        neighbor = board[nr][nc]
                        if neighbor != '0' and neighbor[1] != owner:
                            threat += 1
                score += (10 * threat) if owner == 'B' else (-10 * threat)
    return score



heuristics = {
    "MiddleCellPrior": MiddleCellPrior,
    "CornerFocused": CornerFocused,
    "orb_count_based": orb_count_based,
   
    "h7": h7,
    "h1": h1,
    
}


selected_red_heuristic = None
selected_blue_heuristic = None



def getCM(r,c):
    if((r==0 or r==rows-1) and (c==0 or c==cols-1)):
        return 2;
    elif r==0 or r==rows-1 or c==0 or c==cols-1:
        return 3;
    else:
        return 4;
def CMDetection():
    directions=[(-1,0),(1,0),(0,-1),(0,1)]
    queue=deque()

    for r in range(rows):
        for c in range(cols):
            if board[r][c]!='0':
                count=int(board[r][c][0])
                if(count==getCM(r,c)):
                    queue.append((r,c))
    while queue:
        r,c=queue.popleft()
        if board[r][c]=='0':
            continue
        count=(int)(board[r][c][0])
        clr=board[r][c][1]
        board[r][c]='0'
        for dr,dc in directions:
            neighbour_row,neighbour_col=r+dr,c+dc
            if 0<=neighbour_row<rows and 0<=neighbour_col<cols:
                if board[neighbour_row][neighbour_col]=='0':
                    board[neighbour_row][neighbour_col]='1'+clr
                else:
                    neighbour_cnt=int(board[neighbour_row][neighbour_col][0])+1
                    board[neighbour_row][neighbour_col]=str(neighbour_cnt)+clr
                if int(board[neighbour_row][neighbour_col][0])==getCM(neighbour_row,neighbour_col):
                    queue.append((neighbour_row,neighbour_col))
        


# Game config
rows, cols = 9,6
board = [["0" for _ in range(cols)] for _ in range(rows)]
currplr = "B"
players_present = {"B": False, "R": False}
depth = 4
cell_size=100










root = tk.Tk()
root.title("AI vs AI Game - Select Heuristics")

# Heuristic selection frame
selection_frame = tk.Frame(root, padx=20, pady=20)
selection_frame.pack()

# Red AI selection
tk.Label(selection_frame, text="Red AI Heuristic:", font=('Helvetica', 12)).grid(row=0, column=0, padx=10, pady=10)
red_heuristic_var = tk.StringVar(value="orb_count_based")
red_menu = tk.OptionMenu(selection_frame, red_heuristic_var, *heuristics.keys())
red_menu.grid(row=0, column=1, padx=10, pady=10)
red_menu.config(width=15)

# Blue AI selection
tk.Label(selection_frame, text="Blue AI Heuristic:", font=('Helvetica', 12)).grid(row=1, column=0, padx=10, pady=10)
blue_heuristic_var = tk.StringVar(value="MiddleCellPrior")
blue_menu = tk.OptionMenu(selection_frame, blue_heuristic_var, *heuristics.keys())
blue_menu.grid(row=1, column=1, padx=10, pady=10)
blue_menu.config(width=15)

# Start game button
start_button = tk.Button(selection_frame, text="Start Game", 
                        font=('Helvetica', 12), 
                        command=lambda: start_game(red_heuristic_var.get(), blue_heuristic_var.get()))
start_button.grid(row=2, columnspan=2, pady=20)

def start_game(red_heuristic_name, blue_heuristic_name):
    """Initialize game with selected heuristics"""
    global selected_red_heuristic, selected_blue_heuristic, board, currplr, players_present,start_time,game_active
    
    # Set the selected heuristics
    selected_red_heuristic = heuristics[red_heuristic_name]
    selected_blue_heuristic = heuristics[blue_heuristic_name]
    
    # Reset game state
    board = [["0" for _ in range(cols)] for _ in range(rows)]
    currplr = "B"
    players_present = {"B": False, "R": False}
    game_active=True
    start_time=time.time()
    
    # Clear the selection screen
    selection_frame.pack_forget()
    
    # Set up game board
    root.title(f"AI vs AI Game - Red: {red_heuristic_name} vs Blue: {blue_heuristic_name}")
    
    # Create game board cells
    global cells
    cells = [[None for _ in range(cols)] for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            canvas = tk.Canvas(root, width=cell_size, height=cell_size, 
                             bg='white', highlightthickness=1, highlightbackground="black")
            canvas.grid(row=r, column=c)
            cells[r][c] = canvas
    
    # Add status label
    global status_label
    status_label = tk.Label(root, text="Blue to move", font=("Helvetica", 14))
    status_label.grid(row=rows, column=0, columnspan=cols)
    
    # Start the AI vs AI game
    root.after(1000, ai_vs_ai_turn)




def draw_orb(canvas, count, color):
    canvas.delete("all")
    count = int(count)
    radius = 20
    center = cell_size // 2

    if count == 1:
       
        canvas.create_oval(center - radius, center - radius,
                           center + radius, center + radius,
                           fill=color, outline="")

    elif count == 2:
        
        offset = 15
        canvas.create_oval(center - offset - radius, center - radius,
                           center - offset + radius, center + radius,
                           fill=color, outline="")
        canvas.create_oval(center + offset - radius, center - radius,
                           center + offset + radius, center + radius,
                           fill=color, outline="")

    elif count == 3:
        # Three orbs in triangle layout
        offset_x = 13
        offset_y = 11
        # Bottom-left
        canvas.create_oval(center - offset_x - radius, center + offset_y - radius,
                           center - offset_x + radius, center + offset_y + radius,
                           fill=color, outline="")
        # Bottom-right
        canvas.create_oval(center + offset_x - radius, center + offset_y - radius,
                           center + offset_x + radius, center + offset_y + radius,
                           fill=color, outline="")
        # Top-center
        canvas.create_oval(center - radius, center - offset_y - radius,
                           center + radius, center - offset_y + radius,
                           fill=color, outline="")


def update_gui():
    for r in range(rows):
        for c in range(cols):
            cell = board[r][c]
            canvas = cells[r][c]
            canvas.delete("all")  # Clear previous drawings
            if cell != '0':
                count = int(cell[0])
                color = 'red' if 'R' in cell else 'blue'
                draw_orb(canvas, count, color)


def update_status():
    status_label.config(text=f"{'Blue' if currplr == 'B' else 'Red'} to move")

def termination(board):
    has_red=False
    has_blue=False
    mc=0
    for row in board:
        for cell in row:
            if cell!='0':
                mc+=1
                if cell[1]=='R':
                    has_red=True
                elif cell[1]=='B':
                    has_blue=True
    return mc>1 and has_red!=has_blue

def get_valid_moves(board, player):
    moves = []
    for r in range(rows):
        for c in range(cols):
            if board[r][c] == "0" or board[r][c][1] == player:
                moves.append((r, c))
    return moves

def make_move(board, move, player):
    r, c = move
    if board[r][c] == "0":
        board[r][c] = "1" + player
    elif board[r][c][1] == player:
        count = int(board[r][c][0]) + 1
        board[r][c] = str(count) + player
    return board

def minimax(board, depth, alpha, beta, maximizingPlayer, heuristic):
    if maximizingPlayer:
        return max_value(board, depth, alpha, beta, heuristic)
    else:
        return min_value(board, depth, alpha, beta, heuristic)

def max_value(board, d, alpha, beta, heuristic):
    if d == 0 or termination(board):
        return heuristic(board), None
    player = 'B'
    moves = get_valid_moves(board, player)
    v = float('-inf')
    action = None
    for move in moves:
        r, c = move
        if board[r][c] != '0' and board[r][c][1] != player:
            continue
        new_board = [row[:] for row in board]
        make_move(new_board, move, player)
        val, _ = min_value(new_board, d - 1, alpha, beta, heuristic)
        if val > v:
            v = val
            action = move
        alpha = max(alpha, v)
        if beta <= alpha:
            break
    return v, action

def min_value(board, d, alpha, beta, heuristic):
    if d == 0 or termination(board):
        return heuristic(board), None
    player = 'R'
    moves = get_valid_moves(board, player)
    v = float('inf')
    action = None
    for move in moves:
        r, c = move
        if board[r][c] != '0' and board[r][c][1] != player:
            continue
        new_board = [row[:] for row in board]
        make_move(new_board, move, player)
        val, _ = max_value(new_board, d - 1, alpha, beta, heuristic)
        if val < v:
            v = val
            action = move
        beta = min(beta, v)
        if beta <= alpha:
            break
    return v, action

def check_winner():
    if not (players_present["R"] and players_present["B"]):
        return False
    has_red = False
    has_blue = False
    for r in range(rows):
        for c in range(cols):
            if board[r][c] != '0':
                if board[r][c][1] == 'R':
                    has_red = True
                elif board[r][c][1] == 'B':
                    has_blue = True
    if has_red and not has_blue:
        show_winner("Red")
        return True
    elif has_blue and not has_red:
        show_winner("Blue")
        return True
    return False
def show_winner(player):
    global game_active,start_time
    if game_active:
        game_active = False
        elapsed_time = time.time() - start_time
        messagebox.showinfo("Game Over", f"{player} player wins!\nTime taken: {elapsed_time:.2f} seconds")

    



def ai_vs_ai_turn():
    global board, currplr
    if check_winner():
        return

    heuristic = selected_blue_heuristic if currplr == 'B' else selected_red_heuristic
    maximizing = currplr == 'B'
    _, move = minimax(board, depth, float('-inf'), float('inf'), maximizing, heuristic)

    if move:
        r, c = move
        make_move(board, move, currplr)
        CMDetection()
        update_gui()

    if termination(board):
        show_winner(currplr)
        return

    currplr = 'R' if currplr == 'B' else 'B'
    update_status()
    root.after(1000, ai_vs_ai_turn)


root.after(1000, ai_vs_ai_turn)
root.mainloop()
