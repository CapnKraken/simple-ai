import pygame
import random

# Initialize the circle-or-line module.
# This will generate the training data file based on how much training data you want.
def init_col(train_count:int, surf_size=16):
    pygame.init()
    main_surf = pygame.Surface((surf_size,surf_size))
    main_surf.fill(color=(0,0,0))
    build_training_file("col_trainer.txt", main_surf, train_count)

# Draws a bunch of circles and lines on a surface and puts numeric representations of them into a file.
def build_training_file(filename:str, surf:pygame.Surface, count:int):
    surfs:list[pygame.Surface] = []
    with open(filename, mode="w") as file:
        file.write("# Circle or line training data\n")
        for _ in range(count):
            # pick between circle or line
            choice = random.randint(0,1)
            surf.fill(color=(0,0,0))
            if choice==0:
                draw_circle(surf)
            else:
                draw_line_horizontal(surf)
            
            if len(surfs) < 16:
                surfs.append(surf.copy())
            
            # Add the surface to the col_trainer file as a training element
            result = get_result(surf, choice==1)
            for item in result:
                file.write(f"{item} ")
            file.write("\n")


# Draws a horizontal line across the given surface       
def draw_line_horizontal(surf:pygame.Surface):
    sz = surf.get_size()[0]
    pt1 = (0, random.randint(0, sz))
    pt2 = (sz, random.randint(0, sz))
    pygame.draw.line(surf, (255,255,255), pt1, pt2, random.randint(1,3))

# Draws a circle on the given surface
def draw_circle(surf:pygame.Surface):
    sz = surf.get_size()[0]
    # Make sure it's not too close to the edge of the surface
    ctr = (random.randint(sz//4, sz-(sz//4)), random.randint(sz//4, sz-(sz//4)))
    rad = random.randint(sz//4,sz//2)
    pygame.draw.circle(surf, (255,255,255), ctr, rad)

# Translates a pygame surface into a valid array of training data.
# The resulting array is made of -1s for black and 1s for white pixels, plus the expected output.
def get_result(surf:pygame.Surface, is_line=False):
    pixarr = pygame.PixelArray(surf)
    resultarr = []
    for line in pixarr:
        for item in line:
            if item == 0:
                resultarr.append(-1)
            else:
                resultarr.append(1)
    # Output: -1 for line, 1 for circle.
    if is_line:
        resultarr.append(-1)
    else:
        resultarr.append(1)
    return resultarr