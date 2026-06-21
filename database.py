import psycopg2
from sqlalchemy import create_engine
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base

engine = create_engine(f"postgresql+psycopg2://postgres:ARTI93636465arti/@localhost/postgres")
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
    size = Column(Integer, default=50)
    errors = Column(Integer, default=0)
    abs_speed = Column(Integer, default=1)
    speed_x = Column(Integer, default=0)
    speed_y = Column(Integer, default=0)

    def __init__(self, nick, address):
        self.nick = nick
        self.address = address

class LocalPlayer:
    def __init__(self, id, nick, new_socket, addr):
        self.id = id
        self.nick = nick
        self.new_socket = new_socket
        self.addr = addr
        self.x = 700//2
        self.y = 500//2
        self.size = 50
        self.abs_speed = 1
        self.db: Users = session.get(Users, self.id)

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
