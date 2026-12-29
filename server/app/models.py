from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# klasa to tabela w bazie, a obiekt to jeden wiersz
# nowa kolumna nie doda się sama do bazy, która już istnieje
class Base(DeclarativeBase):
    pass


class Photo(Base):
    __tablename__ = "photos"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    original_file: Mapped[str]
    added_at: Mapped[str]
    in_show: Mapped[bool] = mapped_column(default=True)
    crop_mode: Mapped[str] = mapped_column(default="fill")
    crop_x: Mapped[int] = mapped_column(default=50)
    crop_y: Mapped[int] = mapped_column(default=50)
    crop_zoom: Mapped[int] = mapped_column(default=100)
    frame_sha256: Mapped[str] = mapped_column(default="")


# ta tabela ma tylko jeden wiersz, bo ramka jest jedna
class Frame(Base):
    __tablename__ = "frame"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(default="Moja ramka")
    interval_s: Mapped[int] = mapped_column(default=30)
    order_mode: Mapped[str] = mapped_column(default="newest")
    playing: Mapped[bool] = mapped_column(default=True)
    brightness: Mapped[int] = mapped_column(default=100)
    show_photo_id: Mapped[int | None]
    show_nr: Mapped[int] = mapped_column(default=0)
    current_photo_id: Mapped[int | None]
    current_since: Mapped[str | None]
    last_seen: Mapped[str | None]
    page_key: Mapped[str]
    frame_token: Mapped[str]
