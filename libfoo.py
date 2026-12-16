import math
import os
import pyxel as px
import random

LOGH='上官清璇'

def log(*args):
  print(f'[{LOGH}]:[{os.times().system.real}] ', *args)

class Vec2:
  def __init__(self, x:float|None=None, y:float|None=None) -> None:
    self.x = x if x is not None else 0.0
    self.y = y if y is not None else 0.0

  def moveBy(self, x: float | None, y: float | None):
    if x is not None:
      self.x += x
    if y is not None:
      self.y += y

  def __sub__(self, other):
    if isinstance(other, Vec2):
      return Vec2(self.x - other.x, self.y - other.y)
    elif isinstance(other, (float, int)):
      return Vec2(self.x - other, self.y - other)
    return NotImplemented

  def __add__(self, other):
    if isinstance(other, Vec2):
      return Vec2(self.x + other.x, self.y + other.y)
    elif isinstance(other, (float, int)):
      return Vec2(self.x + other, self.y + other)
    return NotImplemented

  def __mul__(self, other):
    if isinstance(other, Vec2):
      return Vec2(self.x * other.x, self.y * other.y)
    elif isinstance(other, (float, int)):
      return Vec2(self.x * other, self.y * other)
    return NotImplemented

  def __truediv__(self, other):
    if isinstance(other, Vec2):
      return Vec2(self.x / other.x, self.y / other.y)
    elif isinstance(other, (float, int)):
      return Vec2(self.x / other, self.y / other)
    return NotImplemented

  def __div__(self, other):
    return self.__truediv__(other)

class tty3:
  x = 512
  y = 512
  size = Vec2(x, y)

def randp():
  return Vec2(random.randint(tty3.x, tty3.y), random.randint(tty3.x, tty3.y))

def is_overlapping(pos1: Vec2, size1: Vec2, pos2: Vec2, size2: Vec2) -> bool:
  return (
      pos1.x < pos2.x + size2.x
      and pos1.x + size1.x > pos2.x
      and pos1.y < pos2.y + size2.y
      and pos1.y + size1.y > pos2.y
  )

def is_overlapping_x(pos1: Vec2, size1: Vec2, pos2: Vec2, size2: Vec2) -> bool:
  return (
    pos1.x < pos2.x + size2.x
    and pos1.x + size1.x > pos2.x
  )

def is_overlapping_y(pos1: Vec2, size1: Vec2, pos2: Vec2, size2: Vec2) -> bool:
  return (
    pos1.y < pos2.y + size2.y
    and pos1.y + size1.y > pos2.y
  )
  
class Componant:
  def __init__(self) -> None:
    self.pos = Vec2();
    self.size = Vec2();
    self.attr = 'none'
    self.isMovable = True

  def setPosition(self, pos: Vec2):
    self.pos = pos

  def setSize(self, size: Vec2):
    self.size = size

  def scale(self, factor: Vec2|float|int):
    self.size += factor;

  def move(self, factor: Vec2|float|int):
    self.pos += factor;

  def getPosition(self) -> Vec2:
    return self.pos

  def getSize(self) -> Vec2:
    return self.size

  def draw(self) -> None:
    pass

  def update(self, data) -> None:
    pass

  def moveSimplyIfPossible(self, data, way: Vec2):
    pass

  def moveSelfAndNeighbors(self, data, way: Vec2):
    result = Vec2(way.x, way.y)

    next_x = self.pos + Vec2(way.x, 0)

    for d in data:
      tada = [d for d in data if d is not self]

      if d is self: continue

      if is_overlapping(next_x, self.size, d.pos, d.size):
        result.x = 0
        break

      if d.isMovable:
        d.moveSimplyIfPossible(tada, Vec2(way.x, 0))

    next_y = self.pos + Vec2(0, way.y)

    for d in data:
      if d is self:
        continue

      if is_overlapping(next_y, self.size, d.pos, d.size):
        result.y = 0
        break

      if d.isMovable:
        d.moveSimplyIfPossible(tada, Vec2(0, way.y))

    return result

class Player(Componant):
  def __init__(self) -> None:
    super().__init__()
    self.setSize(Vec2(20, 20))

  def update(self, data: list[Componant]):
    dy = 0
    dx = 0

    if px.btn(px.KEY_RIGHT): dx += 1
    if px.btn(px.KEY_LEFT): dx -= 1
    if px.btn(px.KEY_DOWN): dy += 1
    if px.btn(px.KEY_UP): dy -= 1

    speed = 3

    if dx != 0 and dy != 0:
      dx *= 0.70710678
      dy *= 0.70710678

    dx *= speed
    dy *= speed

    self.move(self.moveSelfAndNeighbors(data, Vec2(dx, dy)))

  def draw(self):
    px.blt(self.pos.x, self.pos.y, 0, 0, 0, 16, 16)

class Wall(Componant):
  def __init__(self, size: Vec2|None=None, pos: Vec2|None=None) -> None:
    super().__init__()
    self.setPosition(pos or Vec2(random.randint(0, 512), 
                           random.randint(0, 512)))
    self.setSize(size or Vec2(random.randint(20, 256), 
                             random.randint(20, 256)))
    self.isMovable = True

  def move(self, relative: Vec2):
    self.pos.moveBy(relative.x, relative.y)

  def update(self, data):
    pass

  def draw(self):
    px.rect(self.pos.x, self.pos.y, 
            self.size.x, self.size.y, px.COLOR_CYAN)

class Trash(Componant):
  def __init__(self) -> None:
    super().__init__()
    super().setPosition(randp())
    self.isMovable = True

class Game:
  def __init__(self, rollback) -> None:
    self.componants: list[Componant] = []
    self.rollback = rollback

  def update(self):
    if px.btn(px.KEY_R):
      self.rollback()

    for comp in self.componants:
      comp.update(self.componants)

  def draw(self):
    px.cls(px.COLOR_BLACK)

    for comp in self.componants:
      comp.draw()

  def implement(self, what: Componant):
    log(f'implements {what.__class__.__name__}')
    self.componants.append(what)

def rollback():
  px.reset()
  meimein()

def meimein():
  log(f'Debug Server started for real!')
  px.init(512, 512, '上官清璇 Shangguan Qingxuan')
  log(f'loading project file')
  px.load('projet.pyxres')
  log(f'starting')
  myGame = Game(rollback)
  myGame.implement(Player())
  for i in range(0, random.randint(10, 100)):
    myGame.implement(Wall())
  px.run(myGame.update, myGame.draw);
  log('exiting')

meimein()