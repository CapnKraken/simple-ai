import pygame
import threading
import perceptron

def GUI_main():
    pygame.init()

    display = pygame.display.set_mode((1080, 720))

    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 45)

    pygame.display.set_caption("AI: Programming Assignment 3")

    COL_WHITE = (255,255,255)   # White
    COL_LGREY = (200,200,200)   # Light grey
    COL_MGREY = (150,150,150)   # Medium grey
    COL_DGREY = (80,80,80)      # Dark grey
    COL_BLACK = (0,0,0)         # Black

    # Set up GUI objects
    select_button_size = (300,60)
    generate_button_size = (400,60)
    action_button_size = (200,60)
    up_down_button_size = (20,20)
    gui_objects:list[gui_object] = [
        gui_select_button("2x2 Brightness", ((10,10),select_button_size), COL_MGREY, COL_WHITE, font, 0, True, COL_DGREY),
        gui_select_button("Shape Classifier", ((770,10),select_button_size), COL_MGREY, COL_WHITE, font, 1, False, COL_DGREY),
        gui_button("Generate Training Set", ((10,200), generate_button_size), COL_LGREY, COL_DGREY, font, 10),
        gui_button("Train", ((10,500), action_button_size), COL_LGREY, COL_MGREY, font, 20),
        gui_button("Test", ((10,600), action_button_size), COL_LGREY, COL_MGREY, font, 30),
        gui_label(((10,680),(10,10)), COL_DGREY, "Output", font),
        gui_button("", ((10,280), up_down_button_size), COL_MGREY, COL_BLACK, font, 40), # training count up
        gui_button("", ((10,320), up_down_button_size), COL_MGREY, COL_BLACK, font, 45), # training count down
        gui_button("", ((310,380), up_down_button_size), COL_MGREY, COL_BLACK, font, 50), # testing count up
        gui_button("", ((310,420), up_down_button_size), COL_MGREY, COL_BLACK, font, 55), # testing count down
        gui_label(((40,300),(10,10)),COL_MGREY,"Training set size: 12", font),
        gui_label(((10,400),(10,10)),COL_MGREY,"Testing set size: 4", font),
        gui_label(((550,150),(10,10)), COL_LGREY, "Training set sample", font),
    ]

    # Get references to certain GUI objects
    select_buttons:list[gui_select_button] = gui_objects[:2]
    result_string:gui_label = gui_objects[5]
    train_size_label:gui_label = gui_objects[10]
    test_size_label:gui_label = gui_objects[11]

    # App variables
    current_selected_perceptron = "brightness"
    working_thread_active = False
    training_set_size = 12
    testing_set_size = 4

    # Start by generating a training set for the brightness problem.
    # This is what it starts on by default.
    current_thread:threading.Thread = start_generate_training_set("brightness", 4, 12)
    working_thread_active = True

    # main application loop
    gui_running = True
    while(gui_running):
        mouse_click_coords = None
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                # stop thread execution
                if working_thread_active:
                    perceptron.shared["kill_flag"] = True
                    current_thread.join()
                gui_running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                # mouse click
                mouse_click_coords = pygame.mouse.get_pos()
        
        # Check if the calculation thread is done
        if working_thread_active:
            if perceptron.shared["finished"]:
                working_thread_active = False
                current_thread.join()
                result_string.set_text(perceptron.shared["result string"])
        
        # Check mouse click, respond if you're touching a button
        if mouse_click_coords and not working_thread_active:

            click_result = None
            for obj in gui_objects:
                # only respond to mouse click if the gui object is a button
                if type(obj) is gui_button or type(obj) is gui_select_button:
                    if obj.render_rect.collidepoint(mouse_click_coords[0], mouse_click_coords[1]):
                        click_result = obj.on_click()
            
            # respond to the click result
            if click_result != None:
                match click_result:
                    case 0 | 1:
                        current_selected_perceptron = (click_result==0)*"brightness"+(click_result==1)*"shapes"
                        select_buttons[click_result].is_selected = True
                        select_buttons[1-click_result].is_selected = False

                        training_set_size = (click_result==0)*12 + (click_result==1)*500
                        testing_set_size = (click_result==0)*4 + (click_result==1)*100

                        # reset set size labels
                        train_size_label.set_text(f"Training set size: {training_set_size}")
                        test_size_label.set_text(f"Testing set size: {testing_set_size}")
                    case 10:
                        # generate training set
                        working_thread_active = True
                        current_thread = start_generate_training_set(current_selected_perceptron, testing_set_size, training_set_size)
                    case 20:
                        # train the perceptron
                        working_thread_active = True
                        current_thread = start_train_perceptron()
                    case 30:
                        # test the perceptron against examples not in the training data
                        working_thread_active = True
                        current_thread = start_test_perceptron()
                    case 40:
                        # increase training size
                        if current_selected_perceptron == "brightness":
                            training_set_size += 1
                        else:
                            training_set_size += 10

                        # update set size labels
                        train_size_label.set_text(f"Training set size: {training_set_size}")
                        test_size_label.set_text(f"Testing set size: {testing_set_size}")
                    case 45:
                        # decrease training size
                        if current_selected_perceptron == "brightness":
                            training_set_size -= 1
                        else:
                            training_set_size -= 10

                        # update set size labels
                        train_size_label.set_text(f"Training set size: {training_set_size}")
                        test_size_label.set_text(f"Testing set size: {testing_set_size}")
                    case 50:
                        # increase testing size
                        if current_selected_perceptron == "brightness":
                            testing_set_size += 1
                        else:
                            testing_set_size += 10

                        # update set size labels
                        train_size_label.set_text(f"Training set size: {training_set_size}")
                        test_size_label.set_text(f"Testing set size: {testing_set_size}")
                    case 55:
                        # decrease testing size'
                        if current_selected_perceptron == "brightness":
                            testing_set_size -= 1
                        else:
                            testing_set_size -= 10

                        # update set size labels
                        train_size_label.set_text(f"Training set size: {training_set_size}")
                        test_size_label.set_text(f"Testing set size: {testing_set_size}")

              
        # Render the display
        display.fill(COL_WHITE)

        for obj in gui_objects:
            obj.render(display)
        
        # Display the visual of the training set sample
        pygame.draw.rect(display, COL_MGREY, (490,190,460,460))
        surf_list:list[pygame.Surface] = perceptron.shared.get("surface")
        if surf_list:
            for i, item in enumerate(surf_list):
                display.blit(pygame.transform.scale(item, (100,100)), (500+((i%4)*110),200+(i//4)*110))

        pygame.display.flip()
        clock.tick(60)
    
# This one must be run first so that a perceptron exists when the other buttons are pressed.
# In addition to generating the training set, this thread also sets up other useful things for the perceptron.
def start_generate_training_set(problem:str, test_count:int, train_count:int):
    new_thread = threading.Thread(target=perceptron.thread_generate_training_set(problem, test_count, train_count))
    new_thread.start()
    return new_thread

# Start a thread to train the perceptron.
def start_train_perceptron():
    new_thread = threading.Thread(target=perceptron.thread_train_perceptron())
    new_thread.start()
    return new_thread

# Start a thread to test the perceptron.
def start_test_perceptron():
    new_thread = threading.Thread(target=perceptron.thread_test_perceptron())
    new_thread.start()
    return new_thread

# GUI OBJECTS ------------------------------------------------------- #
# I was able to re-use most of this code from Assignment 2.
# The only new GUI object is the gui_select_button.

# parent class for all gui objects
class gui_object:
    def __init__(self, rect:tuple, color):
        self.render_rect = pygame.Rect(rect[0], rect[1])
        self.render_surface = pygame.Surface(rect[1])
        self.render_surface.fill(color=color)

    def render(self, screen:pygame.Surface):
        screen.blit(self.render_surface, self.render_rect)

# just a text label
class gui_label(gui_object):
    def __init__(self, rect:tuple, color, text:str, font:pygame.font.Font):
        super().__init__(rect, color)
        self.font = font
        self.init_rect = rect
        self.color = color

        self.text_surface = font.render(text, True, color)
        self.text_rect = pygame.Rect((0,0),self.text_surface.get_size())
        self.text_rect.topleft = rect[0]
    
    def render(self, screen:pygame.Surface):
        screen.blit(self.text_surface, self.text_rect)
    
    def set_text(self, text:str):
        self.text_surface = self.font.render(text, True, self.color)
        self.text_rect = pygame.Rect((0,0),self.text_surface.get_size())
        self.text_rect.topleft = self.init_rect[0]

# class to represent a gui button
class gui_button(gui_object):
    def __init__(self, text:str, dimensions:tuple, color, txcolor, font:pygame.font.Font, function:int):
        super().__init__(dimensions, color)

        self.function = function
        self.text = text

        # draw the text
        self.text_surface = font.render(text, True, txcolor)
        self.text_rect = pygame.Rect((0,0), self.text_surface.get_size())
        self.text_rect.center = self.render_rect.center
        
    def render(self, screen:pygame.Surface):
        super().render(screen)
        screen.blit(self.text_surface, self.text_rect)
    
    def on_click(self):
        return self.function

# It's a button that will be a different color depending on whether or not it's selected.
# Used for the problem selection at the top of the GUI window.
class gui_select_button(gui_button):
    def __init__(self, text:str, dimensions:tuple, color, txcolor, font:pygame.font.Font, function:int, is_selected, selected_color):
        super().__init__(text, dimensions, color, txcolor, font, function)
        self.is_selected = is_selected
        self.selected_color = selected_color
        self.color = color
        self.my_color = None
    
    def render(self, screen:pygame.surface):
        # Update the button's color if it's selected.
        if self.is_selected:
            color=self.selected_color
        else:
            color=self.color
        
        if self.my_color != color:
            self.render_surface.fill(color=color)
        super().render(screen)

# ------------------------------------------------------------------- #

# run the GUI program
GUI_main()