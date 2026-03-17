from mazegen import a_maze
from parsing import get_config
import os
import time
import sys

GREEN   = "\033[92m"
RED     = "\033[91m"
YELLOW  = "\033[93m"
BLUE    = "\033[94m"
MAGENTA = "\033[95m"
CYAN    = "\033[96m"
WHITE   = "\033[97m"
RESET   = "\033[0m"


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def create_maze(width, height, entry, exit_, seed, perfect, output_file):
    maze = a_maze.get_maze(width, height, entry, exit_, perfect, output_file, seed)
    grid = maze.creat_grid()

    maze.place_42_pattern(grid)

    if seed:
        maze.init_random()

    maze.generate_maze(grid)

    if not perfect:
        maze.break_random_walls(grid)

    path = maze.shortest_path(grid)
    path_coords = maze.path_to_coords(path)
    maze.write_output(grid, path)
    if maze.has_3x3_open(grid):
        raise ValueError("Maze has open area")

    return maze, grid, path_coords


def render_in_ascii(grid, maze, path_coords, entry, exit_,
                    color_42=RESET, color_wall=YELLOW):

    height = len(grid)
    width = len(grid[0])

    print(f"{color_wall}╔{RESET}" + f"{color_wall}═══╦{RESET}" * (width - 1) + f"{color_wall}═══╗{RESET}")

    for y in range(height):
        line_cells = f"{color_wall}║{RESET}"
        line_walls = f"{color_wall}╠{RESET}"

        for x in range(width):
            cell = grid[y][x]

            if (x, y) == entry:
                content = f"{YELLOW} ♛ {RESET}"
            elif (x, y) == exit_:
                content = f"{YELLOW} ⚑ {RESET}"
            elif maze.is_fully_closed(cell):
                content = f"{color_42}███{RESET}"
            elif (x, y) in path_coords:
                content = f"{GREEN} ⬢ {RESET}"
            else:
                content = "   "

            line_cells += content
            line_cells += f"{color_wall}║{RESET}" if cell.walls["E"] else " "

            line_walls += f"{color_wall}═══{RESET}" if cell.walls["S"] else "   "
            line_walls += f"{color_wall}╬{RESET}" if x < width - 1 else f"{color_wall}╣{RESET}"

        print(line_cells)

        if y != height - 1:
            print(line_walls)

    print(f"{color_wall}╚{RESET}" + f"{color_wall}═══╩{RESET}" * (width - 1) + f"{color_wall}═══╝{RESET}")


def main():
    if len(sys.argv) != 2:
        print("Usage: python draw_maze.py <config_file>")
        sys.exit(1)
    config_file = sys.argv[1]

    try:
        config = get_config(config_file)
    except Exception as e:
        print(f"{RED}Config Error: {e}{RESET}")
        sys.exit(1)

    width = config['WIDTH']
    height = config['HEIGHT']
    entry = config['ENTRY']
    exit_ = config['EXIT']
    seed = config['SEED']
    perfect = config['PERFECT']
    output_file = config['OUTPUT_FILE']

    available_colors = [GREEN, RED, YELLOW, BLUE, MAGENTA, CYAN, WHITE]
    current_color_index = 0

    maze, grid, path_coords = create_maze(width, height, entry, exit_, seed, perfect, output_file)
    if entry == exit_:
        raise ValueError("exit must not be the same as entry")

    while True:
        clear_screen()

        active_color = available_colors[current_color_index]
        render_in_ascii(grid, maze, path_coords, entry, exit_,
                        color_42=active_color,
                        color_wall=active_color)

        print(f"\n{YELLOW}=== A-Maze-ing Menu ==={RESET}")
        print("1. Regenerate New Maze")
        print("2. Change Colors")
        print("3. Animate Path Finding")
        print("Q. Quit")

        choice = input(f"\n{YELLOW}Choose (1/2/3/Q): {RESET}").strip().upper()

        if choice == '1':
            maze, grid, path_coords = create_maze(width, height, entry, exit_, seed, perfect, output_file)

        elif choice == '2':
            current_color_index = (current_color_index + 1) % len(available_colors)

        elif choice == '3':
            animated_coords = []

            for step in path_coords:
                animated_coords.append(step)
                clear_screen()
                render_in_ascii(grid, maze, animated_coords, entry, exit_,
                                color_42=active_color,
                                color_wall=active_color)
                time.sleep(0.3)

        elif choice == 'Q':
            break


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")