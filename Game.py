import random
import tkinter as tk
from collections import deque
from tkinter import messagebox
import copy
import os
import time
 

start_time=None

from tkinter import simpledialog
from tkinter import ttk

# Add this global variable


def middleCellPrior(board):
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


#check how many ai cells are one step away from explosion and if exploded can affect opponent cell.this is not good.
# def pocha(board):
#     value=0
#     directions=[(-1,0),(1,0),(0,1),(0,-1)]
#     for r in range(rows):
#         for c in range(cols):
#             if board[r][c]!='0' and board[r][c]=='B' :
#                 present_orbs=int(board[r][c][0])

#                 if present_orbs==getCM(r,c)-1:
#                     for dr,dc in directions:
#                         neighRow,neighCol=r+dr,c+dc
#                         if 0<=neighRow<rows and 0<=neighCol<cols:
#                             if(board[neighRow][neighCol]!='0' and board[neighRow][neighCol][1]=='R'):
#                                 value+=int(board[neighRow][neighCol][0])*0.8
#     return value

#here it gave high penalty for enemy threats.like if enemy about to explode.but if B about to expode give rewards
# def h8 (board):
#     score = orb_count_based(board)
#     for r in range(rows):
#         for c in range(cols):
#             if board[r][c] != '0':
#                 count = int(board[r][c][0])
#                 cm = getCM(r,c)
#                 if count == cm - 1:  # About to explode
#                     if board[r][c][-1] == 'B':
#                         score += 10
#                     else:
#                         score -= 15  # Higher penalty for enemy threats
#     return score


#it combines many possible factors.giving orb count 40% prob and etc
def h1(board):
    score=0
    bs=0
    rs=0
    score=orb_count_based(board)*0.4
    corners=[(0,0),(0,cols-1),(rows-1,0),(rows-1,cols-1)]
    for r,c in corners:
        if board[r][c]!='0':
            if board[r][c][1]=='B':
                score+=0.3  #as board[r][c][0] would be 1 for corner cases
            else:
                score-=0.3
    for r in range(rows):
        for c in range(cols):
            if board[r][c]!='0':
                count=int(board[r][c][0])
                cm=getCM(r,c)
                if count==cm-1:
                    if board[r][c][1] =='B':
                        score+=count+0.3
                    else:
                        score-=0.3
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




def h2(board):
    red_score = 0
    blue_score = 0

    for r in range(len(board)):
        for c in range(len(board[0])):
            cell = board[r][c]
            if cell != '0':
                count = int(cell[0])
                owner = cell[1]

             
                neighbors = 4
                if r == 0 or r == len(board)-1:
                    neighbors -= 1
                if c == 0 or c == len(board[0])-1:
                    neighbors -= 1

                weight = count
                if count == neighbors - 1:
                    weight += 1  

                if owner == 'B':
                    blue_score += weight
                else:
                    red_score += weight

    return blue_score - red_score



selected_heuristic = h1  # Default heuristic
def choose_heuristic():
    global selected_heuristic
    
    # Create a new top-level window
    select_win = tk.Toplevel()
    select_win.title("AI Strategy Selection")
    select_win.geometry("400x350")
    select_win.resizable(False, False)
    select_win.configure(bg="#f5f5f5")
    
    # Center the window
    select_win.update_idletasks()  #update_idletasks() ensures the geometry info is up to date.
    width = select_win.winfo_width()
    height = select_win.winfo_height()
    x = (select_win.winfo_screenwidth() // 2) - (width // 2)
    y = (select_win.winfo_screenheight() // 2) - (height // 2)
    select_win.geometry(f"+{x}+{y}")

    # Header
    header = tk.Frame(select_win, bg="#4a6fa5", height=50)
    header.pack(fill="x")
    tk.Label(header, 
            text="Select AI Strategy", 
            font=("Arial", 14, "bold"), 
            bg="#4a6fa5", 
            fg="white").pack(pady=10)

    # Options frame
    options_frame = tk.Frame(select_win, bg="#f5f5f5", padx=20, pady=10)
    options_frame.pack(fill="both", expand=True)

    # Heuristic options with brief descriptions
    options = [
        ("1. h1 - Balanced", "Good all-around strategy"),
        ("2. capture_potential - Aggressive", "Attacks enemy"),
        ("3. middleCellPrior - Central", "Controls middle areas"),
        ("4. CornerFocused - Corners", "Secures corners first"),
        ("5. orb_count - Simple", "Counts orbs only")
    ]

    # Create radio buttons
    selected = tk.IntVar(value=1)  # Default to h1
    
    for i, (text, desc) in enumerate(options, 1):
        frame = tk.Frame(options_frame, bg="#f5f5f5")
        frame.pack(fill="x", pady=2)
        
        tk.Radiobutton(
            frame, 
            text=text,
            variable=selected,
            value=i,
            font=("Arial", 10),
            bg="#f5f5f5",
            activebackground="#f5f5f5",
            selectcolor="#4a6fa5"
        ).pack(anchor="w", side="left")
        
        tk.Label(
            frame,
            text=desc,
            font=("Arial", 8),
            bg="#f5f5f5",
            fg="#555"
        ).pack(anchor="w", side="left", padx=10)

    # Confirm button
    def confirm():
        heuristics = {
            1: h1,
            2: h2,
            3: h_capture_potential,
            4: middleCellPrior,
            5: CornerFocused,
            6: orb_count_based
        }
        global selected_heuristic
        selected_heuristic = heuristics[selected.get()]
        select_win.destroy()

    button_frame = tk.Frame(select_win, bg="#f5f5f5", pady=10)
    button_frame.pack(fill="x")
    
    tk.Button(
        button_frame,
        text="Confirm Selection",
        font=("Arial", 10, "bold"),
        bg="#4a6fa5",
        fg="white",
        activebackground="#3a5a80",
        relief="sunken",
        padx=20,
        pady=5,
        command=confirm
    ).pack()

    # Make window modal
    select_win.grab_set()  #grab_set() makes the window modal, meaning it captures all input until it’s closed 
    select_win.wait_window()




# def choose_heuristic():
#     global selected_heuristic
#     root = tk.Tk()
#     root.withdraw()  # Hide the main window
    
#     # Create heuristic selection dialog
#     choice = simpledialog.askinteger(
#         "Select Heuristic",
#         "Choose heuristic for AI:\n"
#         "1. h1 (Default)\n"
#         "2. h2\n"
#         "3. h7\n"
#         "4. h8\n"
#         "5. middleCellPrior\n"
#         "6. CornerFocused\n"
#         "7. orb_count_based",
#         parent=root,
#         minvalue=1,
#         maxvalue=7
#     )
    
#     # Map choice to heuristic function
#     heuristics = {
#         1: h1,
#         2: h2,
#         3: h7,
#         4: h8,
#         5: middleCellPrior,
#         6: CornerFocused,
#         7: orb_count_based
#     }
    
#     if choice:
#         selected_heuristic = heuristics[choice]
    
#     root.destroy()




currplr = "R"  
move_count = 0
players_present = {"R": False, "B": False}
rows, cols = 9, 6
board=[]
for i in range(rows):
    row=[]
    for j in range(cols):
        row.append('0');
    board.append(row)
cells=[]
for i in range(rows):
    row=[]
    for j in range(cols):
        row.append(None);
    cells.append(row)
cell_size = 100
start_time=time.time()

def save_game_state():
     #with ensures the file is automatically closed after the block finishes.
    with open("gamestate.txt", "w") as f:
        f.write(f"{'Human Move:' if currplr == 'R' else 'AI Move:'}\n")
        
        # Write board state
        for row in board:
            f.write(" ".join(row) + "\n")
save_game_state()

def load_game_state():
    
    
        
            with open("gamestate.txt", "r") as f:
                lines = f.readlines()
              
                    
                header = lines[0].strip()
                if header == "Human Move:":
                    currplr = 'R'
                elif header == "AI Move:":
                    currplr = 'B'
                
                for r, line in enumerate(lines[1:]):
                    board[r] = line.strip().split()
            
            update_gui()
            #update_status()
            
            
        


def on_cell_click(row, col):
    global currplr, move_count, players_present
    if currplr != 'R':  
        return

    if currplr == 'R' and (board[row][col] == '0' or board[row][col][-1] == 'R'):   

    #if board[row][col] == '0' or board[row][col][-1] == currplr:
        if board[row][col] == '0':
            board[row][col] = '1' + currplr
        else:
            count = int(board[row][col][0]) + 1
            board[row][col] = str(count) + currplr
        players_present[currplr] = True  
        move_count += 1

        CMDetection()
        #currplr = 'B'



        #save_game_state()
        

        with open("gamestate.txt", "w") as f:
            f.write("Human Move:\n")  
            for row in board:
                f.write(" ".join(row) + "\n")



        update_gui()
        update_status()
        #check_winner()
        #currplr = 'B' if currplr == 'R' else 'R'
        currplr = 'B'
        #execute_ai_turn()
        #root.after(1000, execute_ai_turn) 
        root.after(1000,lambda:mirror_ai_move(row,col))
        #root.after(1000, execute_ai_turn)  # Delay AI move by 1 second
def mirror_ai_move(human_row, human_col):
    global currplr, players_present
    if currplr != 'B':
        print("Not AI's turn, skipping")
        currplr = 'R'
        update_status()
        return

    # Calculate mirrored position
    mirrored_row = rows - 1 - human_row  # e.g., row 0 → 8, row 1 → 7
    mirrored_col = cols - 1 - human_col  # e.g., col 0 → 5, col 1 → 4
    print(f"Human move at ({human_row}, {human_col}), AI mirroring to ({mirrored_row}, {mirrored_col})")

    # Check if the mirrored position is valid
    if 0 <= mirrored_row < rows and 0 <= mirrored_col < cols:
        if board[mirrored_row][mirrored_col] == '0' or board[mirrored_row][mirrored_col][-1] == 'B':
            # Valid move: place AI orb
            if board[mirrored_row][mirrored_col] == '0':
                board[mirrored_row][mirrored_col] = '1B'
            else:
                count = int(board[mirrored_row][mirrored_col][0]) + 1
                board[mirrored_row][mirrored_col] = str(count) + 'B'
            players_present['B'] = True
            CMDetection()
            with open("gamestate.txt", "w") as f:
                f.write("AI Move:\n")
                for row in board:
                    f.write(" ".join(row) + "\n")
            update_gui()
            update_status()
            check_winner()
        else:
            print(f"Invalid mirrored move at ({mirrored_row}, {mirrored_col}): cell owned by Red")
            # Fallback: skip turn or pick another move (optional)
            update_status()
    else:
        print(f"Invalid mirrored coordinates ({mirrored_row}, {mirrored_col}) out of bounds")
        update_status()

    currplr = 'R'



def execute_ai_turn():
    global currplr
    
    if currplr=='B':
        print("ai keno ashena")
        load_game_state()
        print("2")
        
        ai_move_gen()
       # update_gui()
        #save_game_state()
        check_winner()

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
def make_move(board,move,plyIdentity):
    new_bd=copy.deepcopy(board)
    r,c=move

    if new_bd[r][c] != '0' and new_bd[r][c][1] != plyIdentity:
     print(f"Invalid move: {plyIdentity} tried to move at ({r}, {c}) on opponent's cell {new_bd[r][c]}")
     return None


    if new_bd[r][c]=='0':
        new_bd[r][c]='1'+plyIdentity
    else:
        count=int(new_bd[r][c][0])+1
        new_bd[r][c]=str(count)+plyIdentity
    new_bd=CMDetection_second(new_bd)
    return new_bd

def CMDetection_second(new_board):
    directions=[(-1,0),(1,0),(0,-1),(0,1)]
    queue=deque()

    for r in range(rows):
        for c in range(cols):
            if new_board[r][c]!='0':
                count=int(new_board[r][c][0])
                if(count==getCM(r,c)):
                    queue.append((r,c))
    while queue:
        r,c=queue.popleft()
        if new_board[r][c]=='0':
            continue
        count=(int)(new_board[r][c][0])
        clr=new_board[r][c][1]
        new_board[r][c]='0'
        for dr,dc in directions:
            neighbour_row,neighbour_col=r+dr,c+dc
            if 0<=neighbour_row<rows and 0<=neighbour_col<cols:
                if new_board[neighbour_row][neighbour_col]=='0':
                    new_board[neighbour_row][neighbour_col]='1'+clr
                else:
                    neighbour_cnt=int(new_board[neighbour_row][neighbour_col][0])+1
                    new_board[neighbour_row][neighbour_col]=str(neighbour_cnt)+clr
                if int(new_board[neighbour_row][neighbour_col][0])==getCM(neighbour_row,neighbour_col):
                    queue.append((neighbour_row,neighbour_col))

    return new_board
            
 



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

def minimax(board, depth, alpha, beta, maximizingPlayer):
    if maximizingPlayer:
        return max_value(board, depth, alpha, beta)
    else:
        return min_value(board, depth, alpha, beta)


def max_value(board,d, alpha, beta):
    if d==0 or termination(board):
        #return h1(board),None
        return selected_heuristic(board),None 
    player='B'
    moves=get_valid_moves(board,player)
    #print(moves)
    if not moves:
        #return h1(board),None
        return selected_heuristic(board),None 
    v=float('-inf')
    action=None
    for move in moves:
        r,c=move
        if board[r][c] != '0' and board[r][c][1] != 'B':
            continue        
        new_board=make_move(board,move,player)
        if new_board is None:
            continue
        calculatedVal,_=min_value(new_board,d-1,alpha,beta)
        if calculatedVal>v:
            v=calculatedVal
            action=move
        alpha=max(alpha,v)
        if beta<=alpha:
            break
    return v,action


def min_value(board,d, alpha, beta):
    if d==0 or termination(board):
        #return h1(board),None
        return selected_heuristic(board),None 
    player='R'
    moves=get_valid_moves(board,player)
    if not moves:
        #return h1(board),None
        return selected_heuristic(board),None 
    v=float('inf')
    action=None
    for move in moves:
        r,c=move
        if board[r][c] != '0' and board[r][c][1] != 'R':
            continue
        new_board=make_move(board,move,player)
        if new_board is None:
            continue
        calculatedVal,_=max_value(new_board,d-1,alpha,beta)
        if calculatedVal<v:
            v=calculatedVal
            action=move
        beta=min(beta,v)
        if beta<=alpha:
            break
    return v,action



def ai_move_gen():
    global board,currplr
    print("3")
    _,move=minimax(board,depth=4,alpha=float('-inf'),beta=float('inf'),maximizingPlayer=(currplr=='B'))
    #print(move)
    
    if move is None:
        currplr='R'
        return
    r,c=move

    if board[r][c] != '0' and board[r][c][1] == 'R':
        print(f"Invalid AI move attempted at ({r},{c})")
        currplr = 'R'
        return
    
    


    #print(r,c)
    if board[r][c]=='0':
        board[r][c]='1B'
    else:
        count = int(board[r][c][0]) + 1
        board[r][c] = str(count) + 'B'
    players_present['B']=True
    CMDetection()
    print("before ai update gui")
    #save_game_state()


    with open("gamestate.txt", "w") as f:
            f.write("AI Move:\n")  
            for row in board:
                f.write(" ".join(row) + "\n")


    
    update_gui()
    update_status()
    check_winner()
    
    currplr='R'
    

def check_winner():
    #global move_count
    if not (players_present["R"] and players_present["B"]):
        return
    has_red = False
    has_blue = False
    for r in range(rows):
        for c in range(cols):
            if board[r][c] != '0':
                if board[r][c][1] == 'R' :
                    has_red = True
                elif board[r][c][1] == 'B':
                    has_blue = True
    if has_red and not has_blue:
        show_winner("Red")
    elif has_blue and not has_red:
        show_winner("Blue")
def show_winner(player):
    elapsed_time=time.time()-start_time
    messagebox.showinfo("Game Over", f"{player} player wins!Time taken: {elapsed_time:.2f} seconds")

    # Disabling all further clicks
    for r in range(rows):
        for c in range(cols):
            cells[r][c].unbind("<Button-1>")


def restart_game():
    global board, cells, currplr, move_count, players_present
    currplr = "R"
    move_count = 0
    players_present = {"R": False, "B": False}
    for r in range(rows):
        for c in range(cols):
            board[r][c] = '0'
            canvas = cells[r][c]
            canvas.delete("all")
            #<Button-1> = left mouse button
            canvas.bind("<Button-1>", lambda event, r=r, c=c: on_cell_click(r, c))
           # update_gui()
    #update_status()


def update_status():
    #root.after()
    status_var.set(f"Current Player: {'Red' if currplr == 'R' else 'Blue'}")





def update_gui():
    for r in range(rows):
        for c in range(cols):
            cell = board[r][c]
            canvas = cells[r][c]
            #print("after ai gui")
            if cell == '0':
                canvas.delete("all")
            else:
                count = cell[0]
                color = 'red' if 'R' in cell else 'blue'
                draw_orb(canvas, count, color)


root = tk.Tk()
root.title("Chain Reaction Human vs AI")
root.configure(bg="#993030")
status_var = tk.StringVar()
status_var.set("Current Player: Red")

status_label = tk.Label(root, textvariable=status_var, font=("Helvetica", 14), bg="lightgray")
status_label.grid(row=rows, column=0, columnspan=cols // 2, sticky="we")

restart_button = tk.Button(root, text="Restart Game ", font=("Helvetica", 14),
                           command=restart_game, bg="orange", fg="black")
restart_button.grid(row=rows, column=cols // 2, columnspan=cols - cols // 2, sticky="we")

#root.resizable(False, False)




for r in range(rows):
    for c in range(cols):
        canvas = tk.Canvas(root, width=cell_size, height=cell_size, bg='white', highlightthickness=1, highlightbackground="black")
        canvas.grid(row=r, column=c)
        canvas.bind("<Button-1>", lambda event, r=r, c=c: on_cell_click(r, c))
        cells[r][c] = canvas

update_gui()

#root.mainloop()
# At the end of your file, before mainloop():
if __name__ == "__main__":
    choose_heuristic()
  
    if not os.path.exists("gamestate.txt"):
        save_game_state()
    else:
        load_game_state()
    
    root.mainloop()