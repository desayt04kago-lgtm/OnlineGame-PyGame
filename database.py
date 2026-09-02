# -*- coding: utf-8 -*-
import psycopg2
from sqlalchemy import create_engine
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
import math

engine = create_engine('postgresql+psycopg2://postgres:32881@localhost/registeri')
Session = sessionmaker(bind=engine)
session = Session()
Base = declarative_base()

class Users(Base):
    __tablename__ = 'OnlineGameUsers'
    id = Column(Integer, primary_key=True)
    nick = Column(String)
    address = Column(String)
    x = Column(Integer, default=700//2)
    y = Column(Integer, default=500//2)
    color = Column(String)
    size = Column(Integer, default=50)
    errors = Column(Integer, default=0)
    abs_speed = Column(Integer, default=1)
    speed_x = Column(Integer, default=0)
    speed_y = Column(Integer, default=0)

    def __init__(self, nick, address):
        self.nick = nick
        self.address = address

class LocalPlayer:
    def __init__(self, id, nick,color, new_socket, addr, speed_x, speed_y):
        self.id = id
        self.nick = nick
        self.new_socket = new_socket
        self.addr = addr
        self.x = 700//2
        self.y = 500//2
        self.color = color
        self.size = 50
        self.abs_speed = 1
        self.speed_x = speed_x
        self.speed_y = speed_y
        self.db: Users = session.get(Users, self.id)


    def dvijenie(self):
        self.x += self.speed_x
        self.y += self.speed_y

    def check_eat_player(self, player):
        dx = self.x - player.x
        dy = self.y - player.y
        distance = math.sqrt(dx * dx + dy * dy)
        # Коллизия засчитывается, если центр еды вошел внутрь радиуса игрока
        if self.id == player.id:
            return False
        if self.size > player.size * 1.1:
            if distance < self.size:
                return True
        elif self.size < player.size * 1.1:
            if distance < self.size:
                return False
Base.metadata.create_all(engine)

def merge_new_player(player):
    session.merge(player)
    session.commit()
    return True

def get_user_by_address(addr):
    user = session.query(Users).filter(Users.address == addr).first()
    print(user.id, user.nick)
    return user

def delete_user_by_id(id_user):
    session.query(Users).filter(Users.id == id_user).delete()
    session.commit()
    return True

def update_user_name(id_user, new_nick):
    session.query(Users).filter(Users.id == id_user).update({"nick": new_nick})
    session.commit()

def update_user_color(id_user, new_color):
    session.query(Users).filter(Users.id == id_user).update({"color": new_color})
    session.commit()



