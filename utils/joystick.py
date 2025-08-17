import pygame

class JoystickInput:
    def __init__(self, joystick_id=0):
        pygame.init()
        pygame.joystick.init()
        if pygame.joystick.get_count() == 0:
            print("No joysticks found.")
            self.joystick = None
        else:
            self.joystick = pygame.joystick.Joystick(joystick_id)
            self.joystick.init()
            print(f"Initialized joystick: {self.joystick.get_name()}")
            print(f"  Axes: {self.joystick.get_numaxes()}, Buttons: {self.joystick.get_numbuttons()}")

    def get_input(self):
        pygame.event.pump() # 이벤트 큐 업데이트
        if self.joystick is None:
            return {"axes": [], "buttons": []}

        axes = [self.joystick.get_axis(i) for i in range(self.joystick.get_numaxes())]
        buttons = [self.joystick.get_button(i) for i in range(self.joystick.get_numbuttons())]
        return {"axes": axes, "buttons": buttons}

    def quit(self):
        pygame.quit()