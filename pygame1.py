try:
    import pygame
    import cv2
except Exception as e:
    print("MISSING LIBRARY: ", e)
    exit()


class Vedio():
    def __init__(self, map_name: str) -> None:
        """initialize a Vedio object

        Args:
            map_name (str): the map to execute it's visualization
        """
        self.map_name = map_name
        self.available_maps = ['linear_path', 'simple_fork', 'dead_end_trap',
                               'basic_capacity', 'circular_loop',
                               'priority_puzzle']
        if self.map_name not in self.available_maps:
            raise ValueError("NO VISUALIZATION AVAILABLE FOR THIS MAP")

    def play_visualization(self) -> None:
        """plays the visualization"""
        pygame.init()
        cap = cv2.VideoCapture(self.map_name + '.mp4')
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)

        screen = pygame.display.set_mode((width, height))
        clock = pygame.time.Clock()
        pygame.mixer.init()
        pygame.mixer.set_num_channels(2)

        track1 = pygame.mixer.Sound("muusic.mp3")
        track1.set_volume(0.2)
        channel1 = pygame.mixer.Channel(0)
        channel1.play(track1, loops=-1)

        track2 = pygame.mixer.Sound("keyboard.mp3")
        track2.set_volume(0.2)
        channel2 = pygame.mixer.Channel(1)
        channel2.play(track2, loops=-1)

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
            screen.blit(frame, (0, 0))
            pygame.display.flip()
            clock.tick(fps)

        cap.release()
        pygame.quit()
