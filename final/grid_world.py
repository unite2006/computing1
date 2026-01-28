from pathlib import Path
import pygame
import random

class grid_world:
    def __init__(self):
        # ステップ数
        self.step_counter = 0

        # 行動リスト（上下左右）
        self.action_list = [[0, 1], [0, -1], [1, 0], [-1, 0]]

        # チーズの出現位置
        self.reward_pos_list = [[0, 0], [2, 2], [2, 12], [12, 2], [12, 12]]

        # エピソード終了判定
        self.done = False
        self.MAX_STEP = 1000

        # グリッド設定
        self.GRID_SIZE = 32
        self.XLEN = 15
        self.YLEN = 15
        self.xlen = self.XLEN
        self.ylen = self.YLEN

        # マップデータ
        self.map_data = self.get_map_data()

        # 画面サイズ
        self.WIDTH = self.GRID_SIZE * self.XLEN
        self.HEIGHT = self.GRID_SIZE * self.YLEN
        self.WINDOW_SIZE = (self.WIDTH, self.HEIGHT)

        # pygame 初期化
        pygame.init()
        self.screen = pygame.display.set_mode(self.WINDOW_SIZE)

        # 画像読み込み
        image_dir = Path("images")
        self.img_agent = pygame.transform.smoothscale(
            pygame.image.load(image_dir / "agent.png"),
            (self.GRID_SIZE, self.GRID_SIZE),
        )
        self.img_reward = pygame.transform.smoothscale(
            pygame.image.load(image_dir / "cheese.png"),
            (self.GRID_SIZE, self.GRID_SIZE),
        )
        self.img_bg = pygame.image.load(image_dir / "chip.png")

        # 初期状態
        self.cycle = 2
        self.agent_pos = [1, 1]
        self.reward_pos = self.reward_pos_list[self.cycle]

    def get_map_data(self):
        # 各部屋から移動可能な部屋を表すlistを返す
        map_data = [
            1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,
            1,0,0,0,1,1,1,1,1,1,1,0,0,0,1,
            1,0,0,0,1,1,1,1,1,1,1,0,0,0,1,
            1,0,0,0,0,1,1,1,1,1,0,0,0,0,1,
            1,1,1,0,0,0,1,1,1,0,0,0,1,1,1,
            1,1,1,1,0,0,0,1,0,0,0,1,1,1,1,
            1,1,1,1,1,0,0,0,0,0,1,1,1,1,1,
            1,1,1,1,1,1,0,0,0,1,1,1,1,1,1,
            1,1,1,1,1,0,0,0,0,0,1,1,1,1,1,
            1,1,1,1,0,0,0,1,0,0,0,1,1,1,1,
            1,1,1,0,0,0,1,1,1,0,0,0,1,1,1,
            1,0,0,0,0,1,1,1,1,1,0,0,0,0,1,
            1,0,0,0,1,1,1,1,1,1,1,0,0,0,1,
            1,0,0,0,1,1,1,1,1,1,1,0,0,0,1,
            1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,
        ]

        return map_data

    # １回分の行動を実行
    def step(self, action):
        # doneをFalseに設定
        self.done = False
        # 行動回数(episode_counter)を更新
        self.step_counter += 1

        # 上のリストから移動方向を取得
        agent_action = self.action_list[action]
        # 移動可能かチャック
        self.agent_pos = self.check(agent_action)

        # 今回の１手で得た報酬
        reward = 0.0
        # 移動先がチーズなら報酬 + チーズ移動
        if self.agent_pos == self.reward_pos:
            self.cycle = self.cycle % 4 + 1
            reward = 1.0
            self.reward_pos = self.reward_pos_list[self.cycle]

        # エピソードの終了条件
        if self.step_counter % self.MAX_STEP == 0:
            self.done = True

        # 移動した場所の番号、報酬、doneを返す
        return self.agent_pos, reward, self.done

    def check(self, action):
        # 次に行こうとしている座標
        a_pos = [
            self.agent_pos[0] + action[0],
            self.agent_pos[1] + action[1],
        ]

        # 範囲外なら移動不可（元の位置）
        if (
            a_pos[0] < 0
            or a_pos[0] >= self.XLEN
            or a_pos[1] < 0
            or a_pos[1] >= self.YLEN
        ):
            return self.agent_pos

        # map_data は１次元なので(x + y*幅) で参照
        idx = a_pos[0] + a_pos[1] * self.XLEN
        # 壁(= 1)なら移動不可、それ以外は移動可
        if self.map_data[idx] == 1:
            return self.agent_pos
        return a_pos

    # ゲームを画面に表示する
    def render(self):
        # 元画像の切り取り指定（四分割）
        chip_list = [(0, 0), (32, 0), (0, 32), (32, 32)]

        for y in range(self.YLEN):
            for x in range(self.XLEN):
                i = x + y * self.XLEN
                c = self.map_data[i]
                sx, sy = chip_list[c]
                self.screen.blit(
                    self.img_bg,
                    (x * self.GRID_SIZE, y * self.GRID_SIZE),
                    (sx, sy, self.GRID_SIZE, self.GRID_SIZE),
                )

        self.screen.blit(
            self.img_reward,
            (self.reward_pos[0] * self.GRID_SIZE, self.reward_pos[1] * self.GRID_SIZE),
        )
        self.screen.blit(
            self.img_agent,
            (self.agent_pos[0] * self.GRID_SIZE, self.agent_pos[1] * self.GRID_SIZE),
        )

    def reset(self):
        # ネズミとチーズの位置を初期化
        self.step_counter = 0
        self.agent_pos = [1, 1]
        self.cycle = 2
        self.reward_pos = self.reward_pos_list[self.cycle]
        return self.agent_pos
