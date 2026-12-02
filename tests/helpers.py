from datetime import datetime, timedelta

def details(user):
    return dict(participant_full_name=user.full_name, participant_email=user.email,
                participant_mobile='9876543210', participant_department='MCA',
                participant_year_class='First Year')


def event_data(event=None, **changes):
    day = (datetime.now() + timedelta(days=10)).date().isoformat()
    data = dict(title='Service Event', event_type='Workshop', capacity=10,
                venue='Service Room', organizer='Service Team', description='Test',
                event_date=day, event_time='10:00', end_date=day, end_time='12:00',
                registration_deadline=day+'T09:00', fee='0')
    if event:
        data.update(title=event.event_name, event_type=event.event_type, capacity=event.capacity,
                    venue=event.venue, organizer=event.organizer, description=event.description or '',
                    event_date=event.event_date.isoformat(), event_time=event.event_time.strftime('%H:%M'),
                    end_date=event.end_date.isoformat(), end_time=event.end_time.strftime('%H:%M'),
                    registration_deadline=event.registration_deadline.isoformat(), fee=str(event.fee))
    data.update(changes)
    return data


