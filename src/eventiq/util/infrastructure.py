"""Infrastructure to handle NOAA Storm Events Data"""
from typing import Optional, Any, List, Literal
from pydantic import BaseModel, Field
from datetime import datetime
import pandas as pd

class Temporal(BaseModel):
    """
    Basic temporal field types
    """
    yearmonth: str = Field(str, min_length=6, max_length=6)
    day: int = Field(gt=0, lt=31)
    time: int
    date_time: datetime


class Spatial(BaseModel):
    """
    Basic spatial field types
    """
    lat: float
    lon: float


class SpatioTemporal(BaseModel):
    """
    Basic spatial/temporal field types
    """
    yearmonth: int
    day: int = Field(gt=0, lt=31)
    time: int
    date_time: str
    range: int
    azimuth: Optional[Any] = None
    location: Optional[Any] = None
    lat: float
    lon: float


class ImpactToLife(BaseModel):
    """
    Fields related to impacts to human life
    """
    typ: str
    direct: int = Field(int, ge=0)
    indirect: int = Field(int, ge=0)


class Damages(BaseModel):
    """
    Class to handle damages associated with event
    """
    damage_property: str
    damage_crops: int


class Location(BaseModel):
    """
    Class for location attributes of event
    """
    cz_type: Any
    cz_fips: int
    cz_name: str
    wfo: Optional[Any] = None
    cz_timezone: Literal[
        'EST', 'CST', 'MST', 'PST',
        'EDT', 'CDT', 'MDT', 'PDT'
    ]


class Tornado(BaseModel):
    """
    Class to handle recurring tornado attributes
    """
    tor_f_scale: Literal['F0', 'F1', 'F2', 'F3', 'F4', 'F5']
    tor_length: float
    tor_width: int
    tor_other_wfo: Optional[Any] = None
    tor_other_cz_state: Optional[Any] = None
    tor_other_cz_fips: Optional[Any] = None
    tor_other_cz_name: Optional[Any] = None


class StormEvent(BaseModel):
    """
    Storm Event model

    Attributes
    ----------
    begin: SpatioTemporal

    end: SpatioTemporal

    episode_id: Optional[Any] = None

    event_id: int

    state: str

    state_fips: int

    year: int

    month_name: Literal[str]

    event_type: str
        This should be used for comparison

    location: Location
        Location information

    injuries: ImpactToLife

    deaths: ImpactToLife

    damages: Damages

    source: Optional[Any] = None
        Miscellaneous source attribute

    magnitude: Optional[Any] = None
        Miscellaneous magnitude attribute

    magnitude_type: Optional[Any] = None
        Miscellaneous magnitude type attribute

    flood_cause: Optional[Any] = None
        Miscellaneous flood cause attribute

    category: Optional[Any] = None
        Miscellaneous category attribute

    tornado: Tornado
        Attribute containing tornado descriptors of event

    episode_narrative: Optional[str] = None
        Unstructured, optional narrative of the episode

    event_narrative: Optional[str] = None
        Unstructured, optional narrative of the event

    data_source: str
        Origin of data
    """
    begin: SpatioTemporal
    end: SpatioTemporal

    episode_id: Optional[Any] = None
    event_id: int
    state: str
    state_fips: int
    year: int = Field(ge=1950)
    month_name: Literal[
        'January', 'February', 'March', 'April',
        'May', 'June', 'July', 'August',
        'September', 'October', 'November', 'December'
    ]
    event_type: str
    location: Location
    injuries: ImpactToLife
    deaths: ImpactToLife
    damages: Damages
    source: Optional[Any] = None
    magnitude: Optional[Any] = None
    magnitude_type: Optional[Any] = None
    flood_cause: Optional[Any] = None
    category: Optional[Any] = None
    tornado: Tornado
    episode_narrative: Optional[str] = None
    event_narrative: Optional[str] = None
    data_source: str


class StormEventsDatabase:
    """
    Class to manage flat Storm Events data

    Attributes
    ----------
    data: pandas.DataFrame
        Raw Storm Events data read from file

    events: List[StormEvent]
        List of parsed events of StormEvent type
    """
    def __init__(self,filepath: str):
        self.data = pd.read_csv(filepath)
        self.events: List[StormEvent] = []

    def parse(self, limit: Optional[int] = None) -> None:
        """
        Parse each storm event listed in flat data structure

        Parameters
        ----------
        limit: Optional[int] = None
            Restrict number of rows to process. None will result in all rows
            being processed, while a valid choice for limit must be greater than zero

        Returns
        -------
        None
        """
        if limit is not None and limit < 1:
            raise ValueError(f"Specified limit of {limit} is invalid - choice must be greater than zero")

        # Prep column names for class fields
        self.data.columns = self.data.columns.str.lower()
        # Fill narrative columns
        self.data.episode_narrative = self.data.episode_narrative.fillna('')
        self.data.event_narrative = self.data.event_narrative.fillna('')

        # Optionally limit number of rows to parse
        _data = self.data if limit is None else self.data[:limit]

        # Parse row by row and populate self.events
        for idx, event in self.data[:limit].iterrows():
            _event = event.to_dict()
            self.events.append(
                StormEvent(
                    begin=SpatioTemporal(
                        **{
                            k.replace('begin_',''):v for k,v in _event.items()
                        }
                    ),
                    end=SpatioTemporal(
                        **{
                            k.replace('end_',''):v for k,v in _event.items()
                        }
                    ),
                    location=Location(**_event),
                    injuries=ImpactToLife(
                        typ='injuries',
                        direct=_event['injuries_direct'],
                        indirect=_event['injuries_indirect']
                    ),
                    deaths=ImpactToLife(
                        typ='deaths',
                        direct=_event['deaths_direct'],
                        indirect=_event['deaths_indirect']
                    ),
                    damages=Damages(**_event),
                    tornado=Tornado(**_event),
                    **_event
                )
            )
