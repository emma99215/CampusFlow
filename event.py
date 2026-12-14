"""Define the Event class for CampusFlow."""
from datetime import timedelta

class Event:
    """
    Represent a single occurrence of a campus event.

    Invariants
    ----------
    - event_id is a non-empty string.
    - score is an integer between 1 and 5.
    - end_time is either None or later than start_time.
    """

    def __init__(self, event_id, title, event_type, start_time,
                 end_time, building, campus, url, score=1):
        """ Initialize an Event object.
        Parameters
        ----------
        event_id : str
            Unique identifier of the event occurrence.
        title : str
            Name of the event.
        event_type : str
            Category of the event.
        start_time : datetime
            Start date and time of the event.
        end_time : datetime or None
            End date and time of the event, if available.
        building : str or None
            Building where the event takes place.
        campus : str
            Campus where the event takes place.
        url : str
            Link to the original event page.
        score : int, optional
            User preference score, default is 1.
        """
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("Event ID must be a non-empty string.")

        if type(score) is not int or not 1 <= score <= 5:
            raise ValueError("Score must be an integer between 1 and 5.")

        if end_time is not None and end_time <= start_time:
            raise ValueError("End time must be later than start time.")
        self.event_id = event_id
        self.title = title
        self.event_type = event_type
        self.start_time = start_time
        self.end_time = end_time
        self.building = building
        self.campus = campus
        self.url = url
        self.score = score

    def is_schedulable(self) -> bool:
        """
        Check whether the event is eligible for automatic scheduling.

        Returns
        -------
        bool
            True if the event has a valid end time, occurs within
            a single day, and has a confirmed campus location.
            False otherwise.
        """
        return (
            self.end_time is not None
            and self.start_time.date() == self.end_time.date()
            and self.campus in ("Central", "North"))

    def can_follow(self, previous, same_buffer=10, cross_buffer=30) -> bool:
        """
        Check whether this event can follow the previous event.

        Parameters
        ----------
        previous : Event
            The preceding event.
        same_buffer : int, optional
            Travel time in minutes within the same campus.
        cross_buffer : int, optional
            Travel time in minutes between different campuses.

        Returns
        -------
        bool
            True if both events are schedulable on the same day
            and sufficient travel time is available.
        """
        if not self.is_schedulable() or not previous.is_schedulable():
            return False

        if self.start_time.date() != previous.start_time.date():
            return False

        buffer = same_buffer if self.campus == previous.campus else cross_buffer
        travel_time = timedelta(minutes=buffer)
        return self.start_time >= previous.end_time + travel_time
