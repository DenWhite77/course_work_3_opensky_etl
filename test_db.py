from src.db_manager import DBManager

db = DBManager()

print("=== Страны и количество самолётов ===")
for item in db.get_countries_and_aeroplanes_count():
    print(f"{item['country_name']}: {item['aeroplane_count']}")

print("\n=== Средняя скорость ===")
print(db.get_avg_speed())

print("\n=== Самолёты со скоростью выше средней ===")
for aero in db.get_aeroplanes_with_higher_speed()[:5]:
    print(f"{aero['icao24']} - {aero['callsign']}: {aero['speed']} м/с")

print("\n=== Самолёты с 'ACA' в позывном ===")
for aero in db.get_aeroplanes_with_keyword('ACA'):
    print(f"{aero['icao24']} - {aero['callsign']} ({aero['origin_country']}) - {aero['speed']} м/с")
