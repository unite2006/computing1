import sys

import numpy as np
import pygame
from pygame.locals import *
import matplotlib.pyplot as plt

from grid_world import grid_world
from policy_gradient import network

env = grid_world()
observation = env.reset()
xlen = env.xlen
ylen = env.ylen

pg = network(xlen * ylen, 200, 4)

reward_sum = 0
running_reward = None
prev_x = 0
episode_number = 0

episode_list = []
reward_list = []
running_reward_list = []

plt.ion()

while True:
    env.render()
    prev_pos = observation
    x = np.zeros(shape=(xlen * ylen), dtype=np.int32)
    x[observation[1] * xlen + observation[0]] = 1
    x[env.reward_pos[1] * xlen + env.reward_pos[0]] = 1

    # 今のネズミの位置
    prev_pos = observation

    # チーズの位置
    prev_reward_pos = env.reward_pos

    aprob = pg.forward(x)
    action = pg.select_action(aprob)
    observation, reward, done = env.step(action)
    reward_pos = env.reward_pos
    agent_pos = observation
    reward_sum += reward
    p_pos = abs(reward_pos[0] - prev_pos[0]) + abs(reward_pos[1] - prev_pos[1])
    c_pos = abs(reward_pos[0] - agent_pos[0]) + abs(reward_pos[1] - agent_pos[1])
    if p_pos > c_pos:
        reward += 1
    else:
        reward -= 1

    pg.record_reward(reward)

    for event in pygame.event.get():
        # 画面の閉じるボタンを押したとき
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

    if done:
        episode_number += 1

        if reward_sum != 0:
            pg.backward()

        if episode_number % pg.batch_size == 0:
            pg.update()

        running_reward = (
            reward_sum
            if running_reward is None
            else running_reward * 0.99 + reward_sum * 0.01
        )
        print(
            "ep %d:  episode reward total was %f. running mean: %f"
            % (episode_number, reward_sum, running_reward)
        )

        episode_list.append(episode_number)
        reward_list.append(reward_sum)
        running_reward_list.append(running_reward)

        if episode_number % 10 == 0:
            plt.clf()
            plt.plot(episode_list, reward_list, label="episode reward")
            plt.plot(episode_list, running_reward_list, label="running reward")
            plt.xlabel("Episode")
            plt.ylabel("Reward")
            plt.legend()
            plt.grid(True)                 # 縦横の格子線を表示
            plt.axhline(y=50, linestyle='--')  # y=40 に補助線
            plt.pause(0.01)
        
        reward_sum = 0
        observation = env.reset()  # reset env

    pygame.display.flip()
