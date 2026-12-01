import math
import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0),
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRectかばくだんRect
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue，画面外ならFalse
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    引数：画面Surface
    戻り値：なし
    画面をブラックアウトし、泣いているこうかとんと
    Game Overの文字を5秒間表示する
    """
    bg = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(bg, (0, 0, 0), (0, 0, WIDTH, HEIGHT))
    bg.set_alpha(200)
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    bg.blit(txt, txt_rct)
    cry_img = pg.image.load("fig/8.png")
    cry_rct1 = cry_img.get_rect(center=(WIDTH // 2 - 250, HEIGHT // 2))
    cry_rct2 = cry_img.get_rect(center=(WIDTH // 2 + 250, HEIGHT // 2))
    bg.blit(cry_img, cry_rct1)
    bg.blit(cry_img, cry_rct2)
    screen.blit(bg, [0, 0])
    pg.display.update()
    time.sleep(5)


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    引数：なし
    戻り値：移動量タプルをキー、rotozoomしたこうかとんSurfaceを値とする辞書
    """
    kk_img = pg.image.load("fig/3.png")
    kk_img_flip = pg.transform.flip(kk_img, True, False)  # 左右反転（右向き）
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img, 0, 0.9),
        (-5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),
        (-5, -5): pg.transform.rotozoom(kk_img, -45, 0.9),
        (0, -5): pg.transform.rotozoom(kk_img_flip, 90, 0.9),
        (+5, -5): pg.transform.rotozoom(kk_img_flip, 45, 0.9),
        (+5, 0): pg.transform.rotozoom(kk_img_flip, 0, 0.9),
        (+5, +5): pg.transform.rotozoom(kk_img_flip, -45, 0.9),
        (0, +5): pg.transform.rotozoom(kk_img_flip, -90, 0.9),
        (-5, +5): pg.transform.rotozoom(kk_img, 45, 0.9),
    }
    return kk_dict


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    引数：なし
    戻り値：大きさの異なる爆弾Surfaceのリストと加速度のリストのタプル
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


def calc_orientation(org: pg.Rect, dst: pg.Rect,
                     current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    引数1 org：爆弾Rect
    引数2 dst：こうかとんRect
    引数3 current_xy：現在の速度ベクトル
    戻り値：ノルムが√50に正規化した方向ベクトルのタプル
    （距離が300未満の場合は現在の方向をそのまま返す）
    """
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery
    norm = math.sqrt(dx ** 2 + dy ** 2)
    if norm < 300:
        return current_xy
    return dx / norm * math.sqrt(50), dy / norm * math.sqrt(50)


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_imgs = get_kk_imgs()
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_imgs, bb_accs = init_bb_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.centerx = random.randint(0, WIDTH)
    bb_rct.centery = random.randint(0, HEIGHT)
    vx, vy = +5, +5
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
        screen.blit(bg_img, [0, 0])

        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        kk_img = kk_imgs[tuple(sum_mv)]
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        screen.blit(kk_img, kk_rct)

        idx = min(tmr // 500, 9)  # 約10秒ごとに1段階
        bb_img = bb_imgs[idx]
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]
        bb_rct.move_ip(avx, avy)
        screen.blit(bb_img, bb_rct)

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()