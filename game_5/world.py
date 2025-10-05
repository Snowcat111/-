import  pygame.image

WORLD_WIDTH = 1280*2
WORLD_HEIGHT = 720
TILE_SIZE = 40

ROWS = WORLD_WIDTH // TILE_SIZE
COLS = WORLD_HEIGHT // TILE_SIZE

tile_paths = {
    1: "images(1).jpeg"
}

tiles = {}
for tile in tile_paths:
    image = pygame.image.load(f"Tiles/{tile_paths[tile]}")
    image = pygame.transform.scale(image, (TILE_SIZE,TILE_SIZE))
    tiles[tile] = image

world_data = []

with open("map.txt", "r") as file:
    for line in file:
        row = []
        for s in line:
            if s.isdigit():
                row.append(int(s))
        world_data.append(row)

class World :
    def __init__(self):
        self.list_of_objects = []

    def process_data(self, data):
        for y in range(len(data)):
            for x in range(len(data[y])):
                if data[y][x] > 0 :
                    img = tiles[tile]
                    img_rect = img.get_rect()
                    img_rect.x = x * TILE_SIZE - WORLD_WIDTH // 2
                    img_rect.y = y * TILE_SIZE
                    tile_data = (img,img_rect)
                    self. list_of_objects.append(tile_data)

    def draw(self, screen):
        for tile_data in self.list_of_objects:
            screen.blit(tile_data[0],tile_data[1])
