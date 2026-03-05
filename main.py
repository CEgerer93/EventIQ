"""Main entry to NOAA Storm Events ingestion"""
from optparse import OptionParser
import os
import yaml
from src.eventiq.util.greeting import greet
from src.eventiq.util.infrastructure import StormEventsDatabase

def main():
    """Main routine"""
    greet()

    parser = OptionParser()
    parser.add_option('-y','--yaml', default=None,
                      help='YAML configuration')
    options = parser.parse_args()[0]

    with open(options.yaml, encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # Create a StormEventsDatabase instance
    s = StormEventsDatabase(
            os.path.join(
                config['stormevents_data']['path'],config['stormevents_data']['file']
            )
    )
    s.parse(limit=config['stormevents_data']['limit'])

    for event in s.events:
        print(event)


if __name__ == "__main__":
    main()
