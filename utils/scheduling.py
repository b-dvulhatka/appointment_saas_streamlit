from __future__ import annotations
from datetime import datetime, timedelta, time
from sqlalchemy import select, func, and_
from utils.db import get_session
from utils.models import BusinessProfile, Service, Availability, Appointment, User
import pytz

def parse_hhmm(hhmm: str) -> time:
    h, m = map(int, hhmm.split(":"))
    return time(hour=h, minute=m)

def get_businesses():
    with get_session() as s:
        return s.scalars(select(BusinessProfile)).all()

def get_services(business_id: int):
    with get_session() as s:
        return s.scalars(select(Service).where(Service.business_id == business_id)).all()

def upsert_service(business_id: int, name: str, duration_minutes: int, price: float, service_id: int | None = None):
    with get_session() as s:
        if service_id:
            svc = s.get(Service, service_id)
            if not svc or svc.business_id != business_id: return False
            svc.name = name; svc.duration_minutes = duration_minutes; svc.price = price
        else:
            svc = Service(business_id=business_id, name=name, duration_minutes=duration_minutes, price=price)
            s.add(svc)
        s.commit()
        return True

def list_availability(business_id: int):
    with get_session() as s:
        return s.scalars(select(Availability).where(Availability.business_id == business_id)).all()

def upsert_availability(business_id: int, day_of_week: int, start_time: str, end_time: str, availability_id: int | None = None):
    with get_session() as s:
        if availability_id:
            av = s.get(Availability, availability_id)
            if not av or av.business_id != business_id: return False
            av.day_of_week = day_of_week; av.start_time = start_time; av.end_time = end_time
        else:
            av = Availability(business_id=business_id, day_of_week=day_of_week, start_time=start_time, end_time=end_time)
            s.add(av)
        s.commit()
        return True

def business_of_user(user_id: int) -> BusinessProfile | None:
    with get_session() as s:
        return s.scalar(select(BusinessProfile).where(BusinessProfile.owner_id == user_id))

def user_by_id(user_id: int) -> User | None:
    with get_session() as s:
        return s.get(User, user_id)

def _generate_slots_for_day(business: BusinessProfile, services: list[Service], day: datetime) -> list[tuple[datetime, datetime]]:
    # returns UTC slot tuples
    tz = pytz.timezone(business.timezone or "UTC")
    weekday = day.weekday()  # Mon=0
    with get_session() as s:
        blocks = s.scalars(select(Availability).where(and_(Availability.business_id==business.id, Availability.day_of_week==weekday))).all()
    slots = []
    for block in blocks:
        start_local = tz.localize(datetime.combine(day.date(), parse_hhmm(block.start_time)))
        end_local = tz.localize(datetime.combine(day.date(), parse_hhmm(block.end_time)))
        start_utc = start_local.astimezone(pytz.UTC)
        end_utc = end_local.astimezone(pytz.UTC)
        # Use shortest service duration as step
        step = min((svc.duration_minutes for svc in services), default=30)
        cur = start_utc
        while cur + timedelta(minutes=step) <= end_utc:
            slots.append((cur, cur + timedelta(minutes=step)))
            cur += timedelta(minutes=step)
    return slots

def get_available_slots(business_id: int, service_id: int, start_date: datetime, days: int = 7):
    with get_session() as s:
        business = s.get(BusinessProfile, business_id)
        service = s.get(Service, service_id)
        if not (business and service and service.business_id == business_id):
            return []

        # Preload existing appointments
        end_date = start_date + timedelta(days=days)
        existing = s.scalars(select(Appointment).where(
            and_(
                Appointment.business_id == business_id,
                Appointment.service_id == service_id,
                Appointment.start_utc >= start_date,
                Appointment.end_utc <= end_date,
                Appointment.status != "canceled"
            )
        )).all()
        taken = {(a.start_utc, a.end_utc) for a in existing}

    # Build slots across days
    services = get_services(business_id)
    all_slots = []
    cur_day = start_date
    while cur_day < end_date:
        day_slots = _generate_slots_for_day(business, services, cur_day)
        # Convert step to exact service duration (align to service length)
        service_slots = []
        for st, et in day_slots:
            if (et - st).total_seconds() == service.duration_minutes * 60:
                service_slots.append((st, et))
            else:
                # carve slots of service duration inside the step
                cur = st
                while cur + timedelta(minutes=service.duration_minutes) <= et:
                    service_slots.append((cur, cur + timedelta(minutes=service.duration_minutes)))
                    cur += timedelta(minutes=service.duration_minutes)
        for slot in service_slots:
            if slot not in taken:
                all_slots.append(slot)
        cur_day += timedelta(days=1)
    return sorted(all_slots)

def book_appointment(business_id: int, service_id: int, customer_id: int, start_utc: datetime) -> bool:
    with get_session() as s:
        business = s.get(BusinessProfile, business_id)
        service = s.get(Service, service_id)
        customer = s.get(User, customer_id)
        if not (business and service and customer and service.business_id == business_id):
            return False
        end_utc = start_utc + timedelta(minutes=service.duration_minutes)
        # ensure not taken
        overlapping = s.scalar(select(func.count()).select_from(Appointment).where(
            and_(Appointment.business_id==business_id,
                 Appointment.service_id==service_id,
                 Appointment.status!="canceled",
                 Appointment.start_utc < end_utc,
                 Appointment.end_utc > start_utc)
        ))
        if overlapping and overlapping > 0:
            return False
        appt = Appointment(business_id=business_id, service_id=service_id, customer_id=customer_id,
                           start_utc=start_utc, end_utc=end_utc, status="booked")
        s.add(appt)
        s.commit()
        return True
