"""Игра «Змейка» на Pygame.

Модуль содержит классы игровых объектов и основной игровой цикл.
"""

import random

import pygame


# Размеры игрового поля и ячейки
GRID_SIZE = 20
GRID_WIDTH = 32
GRID_HEIGHT = 24
SCREEN_WIDTH = GRID_SIZE * GRID_WIDTH
SCREEN_HEIGHT = GRID_SIZE * GRID_HEIGHT

# Центральная позиция игрового поля
CENTER_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Цвета
BOARD_BACKGROUND_COLOR = (0, 0, 0)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

# Направления движения
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)

# Клавиши управления и допустимые переходы направлений
KEY_DIRECTION_MAP = {
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_UP, LEFT): UP,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}

# Множество всех ячеек игрового поля
ALL_CELLS = {
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
}


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(self, body_color=BOARD_BACKGROUND_COLOR):
        """Инициализирует базовые атрибуты объекта.

        Args:
            body_color: цвет объекта в формате RGB.
        """
        self.position = CENTER_POSITION
        self.body_color = body_color

    def draw(self, surface):
        """Отрисовывает объект на игровой поверхности.

        Абстрактный метод, предназначенный для переопределения
        в дочерних классах.

        Args:
            surface: поверхность Pygame для отрисовки.
        """
        pass

    def draw_cell(self, surface, position, color):
        """Раскрашивает одну ячейку игрового поля.

        Args:
            surface: поверхность Pygame для отрисовки.
            position: координаты ячейки (кортеж x, y).
            color: цвет заливки в формате RGB.
        """
        rect = pygame.Rect(
            position[0], position[1], GRID_SIZE, GRID_SIZE
        )
        pygame.draw.rect(surface, color, rect)


class Apple(GameObject):
    """Класс яблока, наследуется от GameObject."""

    def __init__(self, occupied_cells):
        """Инициализирует яблоко: задаёт цвет и случайную позицию.

        Args:
            occupied_cells: множество занятых ячеек (тело змейки).
        """
        super().__init__(body_color=APPLE_COLOR)
        self.randomize_position(occupied_cells)

    def randomize_position(self, occupied_cells):
        """Устанавливает случайное положение яблока на свободной ячейке.

        Args:
            occupied_cells: множество занятых ячеек (тело змейки).
        """
        free_cells = ALL_CELLS - set(occupied_cells)
        self.position = random.choice(tuple(free_cells))

    def draw(self, surface):
        """Отрисовывает яблоко на игровой поверхности.

        Args:
            surface: поверхность Pygame для отрисовки.
        """
        self.draw_cell(surface, self.position, self.body_color)


class Snake(GameObject):
    """Класс змейки, наследуется от GameObject."""

    def __init__(self):
        """Инициализирует начальное состояние змейки."""
        super().__init__(body_color=SNAKE_COLOR)
        self.reset()

    def update_direction(self):
        """Обновляет направление движения змейки."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Обновляет позицию змейки.

        Добавляет новую голову в начало списка positions
        и удаляет последний элемент, если длина змейки не увеличилась.
        Сохраняет позицию удалённого сегмента в last для затирания следа.
        """
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_x = (head_x + dx * GRID_SIZE) % SCREEN_WIDTH
        new_y = (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT
        new_head = (new_x, new_y)

        self.last = None
        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self, surface):
        """Отрисовывает змейку на экране, затирая след.

        Args:
            surface: поверхность Pygame для отрисовки.
        """
        if self.last is not None:
            self.draw_cell(surface, self.last, BOARD_BACKGROUND_COLOR)
        self.draw_cell(surface, self.get_head_position(), self.body_color)

    def get_head_position(self):
        """Возвращает позицию головы змейки.

        Returns:
            Кортеж координат головы (первый элемент списка positions).
        """
        return self.positions[0]

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [CENTER_POSITION]
        self.direction = random.choice(DIRECTIONS)
        self.next_direction = None
        self.last = None


def handle_keys(snake):
    """Обрабатывает нажатия клавиш для изменения направления движения.

    Args:
        snake: экземпляр класса Snake.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                raise SystemExit
            new_direction = KEY_DIRECTION_MAP.get(
                (event.key, snake.direction)
            )
            if new_direction is not None:
                snake.next_direction = new_direction


def main():
    """Основной игровой цикл."""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Змейка')
    clock = pygame.time.Clock()

    snake = Snake()
    apple = Apple(snake.positions)

    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        # Проверка, съела ли змейка яблоко
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        # Проверка столкновения змейки с собой
        head = snake.get_head_position()
        if snake.length > 1 and head in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)

        # Отрисовка объектов
        snake.draw(screen)
        apple.draw(screen)

        pygame.display.update()
        clock.tick(20)


if __name__ == '__main__':
    main()
