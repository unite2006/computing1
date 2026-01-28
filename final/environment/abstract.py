import pygame
from pathlib import Path


class Abstract:
    def __init__(self):
        # 移動先の可否を表すpath_listを取得
        self.path = self.path_list()

        # 行動回数(episode_counter)の初期化
        self.episode_counter = 0

        # 移動先の座標を表す move_list を取得（変数名はmove）
        self.move = self.move_list()

        # エピソードの終了を判定するdoneの初期化
        self.done = False

        # 画面のサイズ(window_size)の設定
        self.window_size = (320, 320)

        # Pygameを初期化
        pygame.init()

        # 描画画面の作成
        self.screen = pygame.display.set_mode(self.window_size)

        # グリッドサイズを設定
        self.grid_size = 64

        # ネズミ, チーズ, 背景の画像のパスをそれぞれ設定
        image_dir = Path("final/images")
        self.agent_img_path = image_dir / "agent.png"
        self.reward_img_path = image_dir / "cheese.png"
        self.bg_img_path = image_dir / "background.png"

        # 各種画像の設定
        self.agent_img = pygame.transform.smoothscale(
            pygame.image.load(self.agent_img_path),
            (self. grid_size, self.grid_size)
        )

        self.reward_img = pygame.transform.smoothscale(
            pygame.image.load(self.reward_img_path),
            (self. grid_size, self.grid_size)
        )

        self.bg_img = pygame.transform.smoothscale(
            pygame.image.load(self.bg_img_path),
            self.window_size
        )
        self.rect_bg = self.bg_img.get_rect()

        # 背景画像の左上と右下の角の座標を取得
        self.bg_left_top = (self.rect_bg.left, self.rect_bg.top)
        self.bg_right_bottom = (self.rect_bg.right, self.rect_bg.bottom)

        # ネズミ(=エージェント)とチーズ(=報酬)の初期位置を設定
        self.a_pos = 1
        self.r_pos = 1

    def path_list(self):
        """
        各部屋から移動可能な部屋を表すlistを返す
        """
        effect_path_list = [
            [1, 1, 1, 1, 1],
            [1, 1, 0, 0, 0],
            [1, 0, 1, 0, 0],
            [1, 0, 0, 1, 0],
            [1, 0, 0, 0, 1],
        ]
        return effect_path_list

    def move_list(self):
        """
        各部屋の座標を返す
        """
        move = [
            [160, 160],
            [220, 90],
            [90, 220],
            [220, 220],
            [90, 90],
        ]
        return move

    def step(self, action):
        """
        一回分の行動を実行
        """
        # doneをFalseに設定
        self.done = False

        # 行動回数(episode_counter)を更新
        self.episode_counter += 1

        # check関数でエージェントが移動可能か確認
        self.a_pos, self.r_pos, reward = self.check(action)

        # 行動回数が 100 に達したら done = True
        if self.episode_counter >= 100:
            self.done = True

        # 移動した場所の番号と、報酬と、doneを返す
        return self.a_pos, reward, self.done

    def check(self, tar_pos):
        """
        チェックした移動先と新しい報酬の座標と報酬を返す
        """
        # 報酬を初期化
        reward = 0
        
        # エージェントの選択した部屋へ移動不可能だった場合の返り値処理
        if self.path[self.a_pos][tar_pos] == 0:
            return self.a_pos, self.r_pos, reward
        
        # エージェントの選択した部屋へ移動可能であり、移動先に報酬があった場合の処理
        elif tar_pos == self.r_pos:
            new_r_pos = (self.r_pos % 4) + 1  #チーズの場所更新
            return tar_pos, new_r_pos, reward + 1
        
        # エージェントの選択した部屋へ移動可能だが、移動先に報酬がなかった場合の処理
        else:
            return tar_pos, self.r_pos, reward

    def render(self):
        """
        ゲームを画面に表示する
        """
        # self.moveからネズミとチーズの移動先の座標をそれぞれ取得
        agent_pos = self.move[self.a_pos]
        reward_pos = self.move[self.r_pos]
        
        # 背景画像・チーズ・ネズミをそれぞれ表示
        #背景
        self.screen.blit(self.bg_img, self.rect_bg)

        #チーズ
        self.screen.blit(
            self.reward_img, 
            (reward_pos[0] - self.grid_size / 2,
             reward_pos[1] - self.grid_size / 2)
        )

        #ネズミ
        self.screen.blit(
            self.agent_img, 
            (agent_pos[0] - self.grid_size / 2,
             agent_pos[1] - self.grid_size / 2)
        )
        
        # 画面を更新
        pygame.display.update()

    def reset(self):
        """
        一定回数実行したら、環境をリセットする。
        リセット対象はエージェントと報酬の初期位置。
        メインルーチンで使用するため、エージェントの初期位置を返す
        """
        self.a_pos = 1
        self.r_pos = 1
        self.episode_counter = 0
        self.done = False
        return self.a_pos