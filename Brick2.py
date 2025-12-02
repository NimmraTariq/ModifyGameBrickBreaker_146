import tkinter as tk
import random

WINDOW_WIDTH = 600
WINDOW_HEIGHT = 600
PADDLE_WIDTH = 120
PADDLE_HEIGHT = 15
BALL_DIAMETER = 18

BRICK_COLS = 8
BRICK_ROWS = 5
BRICK_WIDTH = 65
BRICK_HEIGHT = 25

class Paddle:
    def __init__(self, canvas):
        self.canvas = canvas
        self.id = canvas.create_rectangle(
            (WINDOW_WIDTH//2)-(PADDLE_WIDTH//2),
            WINDOW_HEIGHT-40,
            (WINDOW_WIDTH//2)+(PADDLE_WIDTH//2),
            WINDOW_HEIGHT-40+PADDLE_HEIGHT,
            fill="blue"
        )
        self.x = 0
        self.canvas.bind_all("<Left>", self.move_left)
        self.canvas.bind_all("<Right>", self.move_right)

    def move_left(self, event):
        self.x = -6

    def move_right(self, event):
        self.x = 6

    def update(self):
        coords = self.canvas.coords(self.id)
        if 0 <= coords[0] + self.x and coords[2] + self.x <= WINDOW_WIDTH:
            self.canvas.move(self.id, self.x, 0)

class Ball:
    def __init__(self, canvas, paddle, bricks, game):
        self.canvas = canvas
        self.paddle = paddle
        self.bricks = bricks
        self.game = game
        self.id = canvas.create_oval(0, 0, BALL_DIAMETER, BALL_DIAMETER, fill="white")
        self.canvas.move(self.id, WINDOW_WIDTH//2, WINDOW_HEIGHT//2)
        self.x = random.choice([-3,-2,2,3])
        self.y = -3
        self.active = True

    def update(self):
        if not self.active:
            return

        self.canvas.move(self.id, self.x, self.y)
        pos = self.canvas.coords(self.id)

        if pos[0] <= 0 or pos[2] >= WINDOW_WIDTH:
            self.x = -self.x
        if pos[1] <= 0:
            self.y = -self.y
        if pos[3] >= WINDOW_HEIGHT:
            self.game.game_over()

        paddle_pos = self.canvas.coords(self.paddle.id)
        if (pos[2] >= paddle_pos[0] and pos[0] <= paddle_pos[2] and
            pos[3] >= paddle_pos[1] and pos[1] <= paddle_pos[3]):
            self.y = -abs(self.y)

        for brick in self.bricks[:]:
            if brick.hit(pos):
                self.y = -self.y
                points = {1: 10, 2: 20, 3: 30}[brick.health + 1]
                self.game.show_score_popup(points, pos[0], pos[1])
                self.game.score += points
                self.game.update_score()
                if brick.health <= 0:
                    brick.destroy()
                    self.bricks.remove(brick)
                return

        if not self.bricks:
            self.game.next_level()

class Brick:
    def __init__(self, canvas, x, y, health=1):
        self.canvas = canvas
        self.health = health
        colors = {1: "yellow", 2: "orange", 3: "red"}
        self.id = canvas.create_rectangle(x, y, x + BRICK_WIDTH, y + BRICK_HEIGHT, fill=colors[health])
        self.text = canvas.create_text(x + BRICK_WIDTH//2, y + BRICK_HEIGHT//2, text=str(health), fill="black", font=("Arial", 12))

    def hit(self, ball_coords):
        brick_coords = self.canvas.coords(self.id)
        if (ball_coords[2] >= brick_coords[0] and ball_coords[0] <= brick_coords[2] and
            ball_coords[3] >= brick_coords[1] and ball_coords[1] <= brick_coords[3]):
            self.health -= 1
            if self.health > 0:
                colors = {1:"yellow", 2:"orange", 3:"red"}
                self.canvas.itemconfig(self.id, fill=colors[self.health])
                self.canvas.itemconfig(self.text, text=str(self.health))
            return True
        return False

    def destroy(self):
        self.canvas.delete(self.id)
        self.canvas.delete(self.text)

class Game:
    def __init__(self, root):
        self.root = root
        self.root.title("Brick Breaker Modified")
        self.score = 0
        self.level = 1

        self.canvas = tk.Canvas(root, width=WINDOW_WIDTH, height=WINDOW_HEIGHT, bg="black")
        self.canvas.pack()

        self.show_menu()

    def show_menu(self):
        self.canvas.delete("all")
        self.canvas.create_text(WINDOW_WIDTH//2, 250, text="BRICK BREAKER", font=("Arial", 32), fill="white")
        self.canvas.create_text(WINDOW_WIDTH//2, 320, text="Press SPACE to Start", font=("Arial", 18), fill="cyan")
        self.canvas.bind_all("<space>", self.start_game)

    def start_game(self, event):
        self.canvas.delete("all")
        self.score = 0

        self.paddle = Paddle(self.canvas)
        self.bricks = self.create_bricks()
        self.ball = Ball(self.canvas, self.paddle, self.bricks, self)

        self.score_text = self.canvas.create_text(520, 20, text=f"Score: {self.score}", fill="white", font=("Arial", 16))
        self.run()

    def create_bricks(self):
        bricks = []
        for row in range(BRICK_ROWS + self.level - 1):
            for col in range(BRICK_COLS):
                bricks.append(Brick(self.canvas, col*75+10, row*30+30, health=random.choice([1,2,3])))
        return bricks

    def update_score(self):
        self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")

    def show_score_popup(self, points, x, y):
        popup = self.canvas.create_text(x+15, y, text=f"+{points}", fill="white", font=("Arial", 14, "bold"))
        self.animate_popup(popup, 0)

    def animate_popup(self, popup, step):
        if step > 15:
            self.canvas.delete(popup)
            return
        self.canvas.move(popup, 0, -2)
        self.canvas.after(50, lambda: self.animate_popup(popup, step+1))

    def next_level(self):
        self.level += 1
        self.start_game(None)

    def game_over(self):
        self.canvas.delete("all")
        self.canvas.create_text(WINDOW_WIDTH//2, 250, text="GAME OVER", fill="red", font=("Arial", 30))
        self.canvas.create_text(WINDOW_WIDTH//2, 300, text=f"Final Score: {self.score}", fill="white", font=("Arial", 18))
        self.canvas.create_text(WINDOW_WIDTH//2, 350, text="Press SPACE to Restart", fill="cyan", font=("Arial", 18))
        self.canvas.bind_all("<space>", self.start_game)
        self.ball.active = False

    def run(self):
        self.paddle.update()
        self.ball.update()
        self.root.after(16, self.run)

root = tk.Tk()
game = Game(root)
root.mainloop()
