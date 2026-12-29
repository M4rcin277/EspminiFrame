import secrets
from pathlib import Path

from sqlalchemy import create_engine, delete, select
from sqlalchemy.orm import sessionmaker

from app.models import Base, Frame, Photo

FRAME_ID = 1

# sesja to jedna rozmowa z bazą, False pozwala używać obiektów po jej zamknięciu
Session = sessionmaker(expire_on_commit=False)


# łączy się z plikiem bazy i tworzy tabele, jeśli ich nie ma
def init_db(db_file: Path) -> None:
    db_file.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{db_file}")
    Session.configure(bind=engine)
    Base.metadata.create_all(engine)

    if get_frame() is None:
        add_frame()


# za pierwszym razem losuje klucz strony i token ramki
def add_frame() -> None:
    frame = Frame(
        id=FRAME_ID,
        page_key=secrets.token_urlsafe(32),
        frame_token=secrets.token_urlsafe(32),
    )
    with Session() as session:
        session.add(frame)
        session.commit()


def get_frame() -> Frame | None:
    with Session() as session:
        return session.get(Frame, FRAME_ID)


# changes: nazwa kolumny i nowa wartość, np. {"brightness": 40}
def update_frame(changes: dict) -> None:
    with Session() as session:
        frame = session.get(Frame, FRAME_ID)
        for column, value in changes.items():
            setattr(frame, column, value)
        session.commit()


def show_photo(photo_id: int) -> None:
    with Session() as session:
        order_to_show(session, photo_id)
        session.commit()


# większy numer mówi ramce, że ma zmienić zdjęcie
def order_to_show(session, photo_id: int) -> None:
    frame = session.get(Frame, FRAME_ID)
    frame.show_photo_id = photo_id
    # Frame z dużej litery: dodaje baza, więc dwa kliknięcia naraz się nie zgubią
    frame.show_nr = Frame.show_nr + 1


def list_photos() -> list[Photo]:
    with Session() as session:
        newest_first = select(Photo).order_by(Photo.id.desc())
        return list(session.scalars(newest_first))


def get_photo(photo_id: int) -> Photo | None:
    with Session() as session:
        return session.scalar(select(Photo).where(Photo.id == photo_id))


# dodaje zdjęcie i od razu każe ramce je pokazać, zapisuje się oba albo nic
def add_photo(photo: Photo) -> int:
    with Session() as session:
        session.add(photo)
        session.flush()  # baza nadaje zdjęciu id
        order_to_show(session, photo.id)
        session.commit()
        return photo.id


def update_photo(photo_id: int, changes: dict) -> None:
    with Session() as session:
        photo = session.get(Photo, photo_id)
        if photo is None:
            return  # ktoś w międzyczasie usunął zdjęcie
        for column, value in changes.items():
            setattr(photo, column, value)
        session.commit()


def delete_photo(photo_id: int) -> None:
    with Session() as session:
        session.execute(delete(Photo).where(Photo.id == photo_id))
        session.commit()
