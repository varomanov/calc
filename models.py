from sqlalchemy import create_engine, Integer, String, ForeignKey, Float, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, declared_attr, relationship, Session
from sqlalchemy.sql import func
from typing import List
from datetime import datetime

engine = create_engine('sqlite:///bonus.db', echo=False)


class Base(DeclarativeBase):

    @declared_attr.directive
    def __tablename__(cls):
        return cls.__name__.lower() + 's'

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)


class Employee(Base):
    name: Mapped[str] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(50))
    bu: Mapped[str] = mapped_column(String(20))
    created: Mapped[datetime] = mapped_column(
        server_default=func.current_timestamp())
    updated: Mapped[datetime] = mapped_column(
        onupdate=func.current_timestamp(), server_default=func.current_timestamp())

    facts: Mapped[List['Fact']] = relationship(back_populates='employee')


class Type(Base):
    name: Mapped[str] = mapped_column(String(80))
    created: Mapped[datetime] = mapped_column(
        server_default=func.current_timestamp())
    updated: Mapped[datetime] = mapped_column(
        onupdate=func.current_timestamp(), server_default=func.current_timestamp())

    facts: Mapped[List['Fact']] = relationship(back_populates='type')


class Fact(Base):
    evaluation_period: Mapped[str] = mapped_column(String(20))
    employee_id: Mapped[int] = mapped_column(ForeignKey(
        'employees.id', ondelete='SET NULL', onupdate='CASCADE'), nullable=True)
    type_id: Mapped[int] = mapped_column(ForeignKey(
        'types.id', ondelete='SET NULL', onupdate='CASCADE'), nullable=True)
    bonus_pct: Mapped[float] = mapped_column(Float)
    plan: Mapped[float] = mapped_column(Float)
    fact: Mapped[float] = mapped_column(Float)
    fact_user_input: Mapped[float] = mapped_column(Float, default=0)
    fact_pct: Mapped[float] = mapped_column(Float)
    created: Mapped[datetime] = mapped_column(
        server_default=func.current_timestamp())
    updated: Mapped[datetime] = mapped_column(
        onupdate=func.current_timestamp(), server_default=func.current_timestamp())

    employee: Mapped['Employee'] = relationship(back_populates='facts')
    type: Mapped['Type'] = relationship(back_populates='facts')


# Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)


def select_all():
    with Session(engine) as session:
        result = session.scalars(select(Fact))
        return [
            {
                'row_id': i.id,
                'evaluation_period': i.evaluation_period,
                'employee_id': i.employee_id,
                'employee_name': i.employee.name,
                'type_id': i.type_id,
                'type_name': i.type.name,
                'bonus_pct': i.bonus_pct,
                'plan': i.plan,
                'fact': i.fact,
                'fact_pct': i.fact_pct,
                'fact_user_input': i.fact_user_input
            } for i in result
        ]
    
def update_row(row_id, new_value):
    try:
        with Session(engine) as session:
            stmt = session.scalar(select(Fact).where(Fact.id == row_id))
            stmt.fact_user_input = new_value
            session.commit()
            return True
    except:
        return False


def get_by_prod():
    with Session(engine) as session:
        stmt = session.scalars(select(Fact).where(Fact.id < 4))
        return [{'prod': x.type.name, 'result': x.fact, 'to_go': x.plan - x.fact if x.plan - x.fact > 0 else 0} for x in stmt]


if __name__ == '__main__':

    # ДОБАВИМ СОТРУДНИКА
    def add_employee():
        with Session(engine) as session:
            session.add(
                Employee(
                    name="Астраханцева Юлия Владимировна",
                    email="avjulia@mail.ru",
                    bu="Ardemus",
                )
            )
            session.commit()

    # УДАЛИМ СОТРУДНИКА
    def remove_employee(id):
        with Session(engine) as session:
            session.delete(
                session.scalar(select(Employee).where(Employee.id == id))
            )
            session.commit()

    # ДОБАВИМ АКТИВНОСТИ
    lst = ['Трипликсам',
           'Престанс',
           'Престилол',
           'Количество дней на визитах',
           'Число визитов к врачам',
           'Число визитов в аптеки'
           ]

    lst2 = [
        {'evaluation_period': '2022-Q4', 'type_id': 1, 'bonus_pct': 0.3,
            'plan': 50536, 'fact': 46471, 'fact_pct': 0.916},
        {'evaluation_period': '2022-Q4', 'type_id': 2, 'bonus_pct': 0.32,
            'plan': 22472, 'fact': 23576.8, 'fact_pct': 1.049},
        {'evaluation_period': '2022-Q4', 'type_id': 3, 'bonus_pct': 0.28,
            'plan': 4703, 'fact': 4642.62, 'fact_pct': 0.987},
        {'evaluation_period': '2022-Q4', 'type_id': 4, 'bonus_pct': 0,
            'plan': 47, 'fact': 54.75, 'fact_pct': 1.164},
        {'evaluation_period': '2022-Q4', 'type_id': 5, 'bonus_pct': 0,
            'plan': 470, 'fact': 577, 'fact_pct': 1.228},
        {'evaluation_period': '2022-Q4', 'type_id': 6, 'bonus_pct': 0,
            'plan': 141, 'fact': 242, 'fact_pct': 1.716}
    ]

    def add_activity():
        for i in lst:
            with Session(engine) as session:
                session.add(
                    Type(name=i)
                )
                session.commit()

    def fill_fact():
        with Session(engine) as session:
            for i in lst2:
                session.add(
                    Fact(
                        evaluation_period=i['evaluation_period'],
                        employee_id=1,
                        type_id=i['type_id'],
                        bonus_pct=i['bonus_pct'],
                        plan=i['plan'],
                        fact=i['fact'],
                        fact_pct=i['fact_pct'],
                    )
                )
                session.commit()

    # print(select_all())
    # add_employee()
    # add_activity()
    # fill_fact()
