import pygame
import pickle
import random
import sys
import math

pygame.init()

WIDTH, HEIGHT = 1000, 1000
RENDER = True
LOADING_SAVEPOINT = True
screen = None
if not RENDER:
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.HIDDEN)
else:
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Basic Pong")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Paddle settings
PADDLE_WIDTH = 20
PADDLE_HEIGHT = 200
PADDLE_SPEED = 40
MOVEMENT_MULTIPLYER = 0
TERMINAL = False

DISCOUNT = 0.90
ALPHA = 1
EPSILON = 0.0

hashes = []

WALL = True

#left_paddle = pygame.Rect(0, HEIGHT//2 - PADDLE_HEIGHT//2,
                          #PADDLE_WIDTH, PADDLE_HEIGHT)

#if WALL:
    #left_paddle = pygame.Rect(0, HEIGHT//2 - HEIGHT//2,
                          #PADDLE_WIDTH, HEIGHT)


right_paddle = pygame.Rect(WIDTH - PADDLE_WIDTH,
                           HEIGHT//2 - PADDLE_HEIGHT//2,
                           PADDLE_WIDTH, PADDLE_HEIGHT)

# Ball
ball = pygame.Rect(WIDTH//2 - 10, HEIGHT//2 - 10, 20, 20)
ball_speed_x = 30
ball_speed_y = 10

clock = pygame.time.Clock()

def max_random_index(iterable):
    max_value = max(iterable)
    # Get all indices where the max occurs
    max_indices = [i for i, x in enumerate(iterable) if x == max_value]
    # Return a random index
    return random.choice(max_indices)

def get_state():
    return to_descrete(ball.x, ball.y, ball_speed_x, ball_speed_y, right_paddle.y)

def move_paddle(MOVE):
    right_paddle.y += MOVE*PADDLE_SPEED
    if right_paddle.y < 0:
        right_paddle.y = 0
    elif right_paddle.y > HEIGHT - PADDLE_HEIGHT:
        right_paddle.y = HEIGHT - PADDLE_HEIGHT
    return

class state:
    __slots__ = ('x', 'y', 'v_x', 'v_y', 'paddle_y')
    def __init__(self, x, y, v_x, v_y, paddle_y):
        self.x = x
        self.y = y
        self.v_x = v_x
        self.v_y = v_y
        self.paddle_y = paddle_y

    def __hash__(self):
        return hash((self.x, self.y, self.v_x, self.v_y, self.paddle_y))

    def __eq__(self, other):
        if not isinstance(other, state):
            return False
        return (self.x == other.x and 
                self.y == other.y and 
                self.v_x == other.v_x and 
                self.v_y == other.v_y and 
                self.paddle_y == other.paddle_y)



def to_descrete(x, y, v_x, v_y, paddle_y):
    velocities = [-1,0,1]
    possible_locations = [0,1,2,3,4,5,6,7,8,9,10,11,12]
    if v_y > 0:
        v_y = 1
    else:
        v_y = -1
    if -15 > v_y > 15:
        v_y = 0
    else:
        if v_x > 0:
            v_x = 1
        else:
            v_x = -1
    bin_x = min(11, int(x * 12 / WIDTH))
    bin_y = min(11, int(y * 12 / HEIGHT))
    bin_paddle = min(11,math.floor(12 * paddle_y / (HEIGHT-PADDLE_HEIGHT)))
    if v_x not in velocities:
        print('FUCUUUUUUUUUUUUUUCK')
        raise Exception("Something went wrong")
    if v_y not in velocities:
        print('FUCUUUUUUUUUUUUUUCK')
        raise Exception("Something went wrong")
    if bin_x not in possible_locations:
        print('FUCUUUUUUUUUUUUUUCK')
        raise Exception("Something went wrong")
    if bin_y not in possible_locations:
        print('FUCUUUUUUUUUUUUUUCK')
        raise Exception("Something went wrong")
    if bin_paddle not in possible_locations:
        print('FUCUUUUUUUUUUUUUUCK')
        raise Exception("Something went wrong")
    return state(bin_x, bin_y, v_x, v_y, bin_paddle)

class agent:
    def __init__(self):
        self.number_explored = 0
        self.policy = {}
        if LOADING_SAVEPOINT:
            try:
                with open("policy.pkl", "rb") as f:
                    self.policy = pickle.load(f)
            except EOFError:
                self.policy = {}
        self.actions = [-1,1,0]
        self.past_action = None
        self.past_state = None
 
    def get_policy_value(self, state, action):
        if (state, action) in self.policy:
            return self.policy[(state, action)]
        else:
            return (0,0)

    def add_definition(self, resulting_state, resulting_reward):
        resulting_value = float('-inf')
        max_resulting_state = float('-inf')
        for action in self.actions:
            value, N = self.get_policy_value(resulting_state, action)
            max_resulting_state = max(value, max_resulting_state)
            resulting_value = resulting_reward + DISCOUNT*max_resulting_state
        if resulting_state == None:
            resulting_value = -1
        past_state_value, N = self.get_policy_value(self.past_state, self.past_action)
        learning_rate = ALPHA / (ALPHA + N)
        final_value = past_state_value + learning_rate*(resulting_value - past_state_value)
        self.policy[(self.past_state, self.past_action)] = (final_value, N+1)

    def perform_action(self, state):
        values = []
        best_action = None
        if random.random() < EPSILON:
            # Explore: choose a completely random action
            best_action = random.choice(self.actions)
        else:
            for action in self.actions:
                value, N = self.get_policy_value(state, action)
                values.append(value)
            best_action = self.actions[max_random_index(values)]
        self.past_state = state
        self.past_action = best_action
        move_paddle(best_action)
        
player1 = agent()

PLAY_TESTING = False
frame_count = 0
score_counter = 0
max_so_far = 0
sum = 0
num_times = 0

while True:
    frame_count += 1
    clock.tick(30)
    player1.perform_action(get_state())
    value = 0

    # After creating states in your main loop, add:
    if frame_count % 1000 == 0:
        print('Missed, Num Bounce: ', score_counter,' Max so far: ',max_so_far,' Average: ', sum/max(num_times, 1))
        with open("policy.pkl", "wb") as f:
            pickle.dump(player1.policy, f)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            with open("policy.pkl", "wb") as f:
                pickle.dump(player1.policy, f)
            pygame.quit()
            sys.exit()

    keys = pygame.key.get_pressed()

    # Left paddle (W/S)
    #if keys[pygame.K_w] and left_paddle.top > 0:
        #left_paddle.y -= PADDLE_SPEED
    #if keys[pygame.K_s] and left_paddle.bottom < HEIGHT:
        #left_paddle.y += PADDLE_SPEED

    # Right paddle (UP/DOWN)
    if PLAY_TESTING:
        if keys[pygame.K_UP] and right_paddle.top > 0:
            right_paddle.y -= PADDLE_SPEED
        if keys[pygame.K_DOWN] and right_paddle.bottom < HEIGHT:
            right_paddle.y += PADDLE_SPEED

    # Move ball
    ball.x += ball_speed_x
    ball.y += ball_speed_y

    if ball.x > WIDTH:
        TERMINAL = True

    # Top/bottom bounce
    if ball.y < 0:
        ball.y = -ball.y
        ball_speed_y *= -1

    if ball.y > HEIGHT:
        ball.y = 2*HEIGHT - ball.y
        ball_speed_y *= -1

    # Paddle bounce
    if ball.colliderect(right_paddle):
        U = random.uniform(-15, 15) 
        V = random.uniform(-30, 30)
        if ball_speed_x < 45:
            ball_speed_x = -30 + U
        else:
            ball_speed_x = -ball_speed_x + U
        ball_speed_y += random.uniform(-30, 30)
        if abs(ball_speed_y) > 100:
            ball_speed_y = math.copysign(100, ball_speed_y)
        # Prevent overlapping
        TERMINAL = False
        ball.x = (WIDTH - 1) - (PADDLE_WIDTH + ball.width)
        value = 1
        score_counter += 1

    if not TERMINAL:
        player1.add_definition(get_state(), value)

    # Reset if out of bounds
    if ball.x >= WIDTH:
        player1.add_definition(None, -1)   # None indicates terminal state
        ball.center = (WIDTH//2, HEIGHT//2)
        ball_speed_x = 30
        ball_speed_y = 10
        right_paddle.y = (HEIGHT/2) - PADDLE_HEIGHT/2
        max_so_far = max(score_counter, max_so_far)
        sum += score_counter
        num_times += 1
        score_counter = 0

    if ball.x < 0:
        ball.x = -ball.x
        ball_speed_x *= -1

    TERMINAL = False

    if RENDER:
        # Draw
        screen.fill(BLACK)
        #pygame.draw.rect(screen, WHITE, left_paddle)
        pygame.draw.rect(screen, WHITE, right_paddle)
        pygame.draw.ellipse(screen, WHITE, ball)
        pygame.display.flip()