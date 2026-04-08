import pytest

from weather_03.weather_wrapper import WeatherWrapper, LOCATION_URL, BASE_URL, FORECAST_URL

class FakeResponse():
    def __init__(self, status_code, json_data):
        self.status_code = status_code
        self.json_data = json_data

    def json(self):
        return self.json_data

class MockWeatherWrapper(WeatherWrapper):
    def __init__(self, api_key, responses):
        super().__init__(api_key)
        self.responses = responses

    def get(self, city, url):
        key = (city, url)
        return self.responses[key]

def test_init():
    Wrapper = WeatherWrapper("token")

    assert Wrapper.api_key == "token"
    assert Wrapper.location_cache == {}

def test_get_response_city_success():
    Responses = {('Moscow', LOCATION_URL): FakeResponse(200, [{'Key' : '123'}])}

    Wrapper = MockWeatherWrapper('token', Responses)
    Result = Wrapper.get_response_city('Moscow', LOCATION_URL)

    assert Result == [{'Key': '123'}]

def test_get_response_city_error():
    Responses = {('Moscow', LOCATION_URL): FakeResponse(404, [{'Error' : 'Not found'}])}

    Wrapper = MockWeatherWrapper('token', Responses)

    with pytest.raises(AttributeError, match='Incorrect city'):
        Wrapper.get_response_city('Moscow', LOCATION_URL)

def test_get_location_key_from_cache():
    Wrapper = WeatherWrapper('token')
    Wrapper.location_cache['London'] = '404'

    assert Wrapper.get_location_key('London') == '404'

def test_get_location_key_success():
    Responses = {('Moscow', LOCATION_URL): FakeResponse(200, [{'Key' : '123'}])}
    Wrapper = MockWeatherWrapper('token', Responses)

    assert Wrapper.get_location_key('Moscow') == '123'

def test_get_location_key_not_found():
    Responses = {('Moscow', LOCATION_URL): FakeResponse(200, [])}
    Wrapper = MockWeatherWrapper('token', Responses)

    with pytest.raises(ValueError, match='City Moscow not found'):
        Wrapper.get_location_key('Moscow')

def test_get_temperature():
    Responses = {('Moscow', LOCATION_URL): FakeResponse(200, [{'Key' : '123'}]), ('Moscow', BASE_URL + '123'): FakeResponse(200, [{'Temperature': {'Metric': {'Value': 18.5}}}])}
    Wrapper = MockWeatherWrapper('token', Responses)

    assert Wrapper.get_temperature('Moscow') == 18.5

def test_get_tomorrow_temperature():
    Responses = {
        ('Moscow', LOCATION_URL): FakeResponse(200, [{'Key': '123'}]),
        ('Moscow', FORECAST_URL + '123'): FakeResponse(
            200,
            {
                'DailyForecasts': [
                    {'Temperature': {'Maximum': {'Value': 17.0}}},
                    {'Temperature': {'Maximum': {'Value': 21.0}}}
                ]
            }
        )
    }
    Wrapper = MockWeatherWrapper('token', Responses)
    assert Wrapper.get_tomorrow_temperature('Moscow') == 21.0

def test_find_diff_two_cities(monkeypatch):
    Wrapper = MockWeatherWrapper('token', {})

    def MockGetTemperature(city):
        if city == 'London':
            return 10
        return 7

    monkeypatch.setattr(Wrapper, 'get_temperature', MockGetTemperature)

    assert Wrapper.find_diff_two_cities('London', 'Moscow') == 3

def test_get_diff_string_warmer(monkeypatch):
    Wrapper = MockWeatherWrapper('token', {})

    def MockGetTemperature(city):
        if city == 'London':
            return 10
        return 7

    monkeypatch.setattr(Wrapper, 'get_temperature', MockGetTemperature)

    assert Wrapper.get_diff_string('London', 'Moscow') == 'Weather in London is warmer than in Moscow by 3 degrees'

def test_get_diff_string_colder(monkeypatch):
    Wrapper = MockWeatherWrapper('token', {})

    def MockGetTemperature(city):
        if city == 'London':
            return 5
        return 9

    monkeypatch.setattr(Wrapper, 'get_temperature', MockGetTemperature)

    assert Wrapper.get_diff_string('London', 'Moscow') == 'Weather in London is colder than in Moscow by 4 degrees'

def test_get_tomorrow_diff(monkeypatch):
    Wrapper = MockWeatherWrapper('token', {})

    def MockGetTemperature(city):
        return 10

    def MockGetTomorrowTemperature(city):
        return 12

    monkeypatch.setattr(Wrapper, 'get_temperature', MockGetTemperature)
    monkeypatch.setattr(Wrapper, 'get_tomorrow_temperature', MockGetTomorrowTemperature)

    Result = Wrapper.get_tomorrow_diff('London')

    assert Result == 'The weather in London tomorrow will be warmer than today'

def test_get_tomorrow_diff_much_warmer(monkeypatch):
    Wrapper = MockWeatherWrapper('token', {})

    def MockGetTemperature(city):
        return 10

    def MockGetTomorrowTemperature(city):
        return 15

    monkeypatch.setattr(Wrapper, 'get_temperature', MockGetTemperature)
    monkeypatch.setattr(Wrapper, 'get_tomorrow_temperature', MockGetTomorrowTemperature)

    assert Wrapper.get_tomorrow_diff('London') == 'The weather in London tomorrow will be much warmer than today'

def test_get_tomorrow_diff_much_colder(monkeypatch):
    Wrapper = MockWeatherWrapper('token', {})

    def MockGetTemperature(city):
        return 10

    def MockGetTomorrowTemperature(city):
        return 4

    monkeypatch.setattr(Wrapper, 'get_temperature', MockGetTemperature)
    monkeypatch.setattr(Wrapper, 'get_tomorrow_temperature', MockGetTomorrowTemperature)

    assert Wrapper.get_tomorrow_diff('London') == 'The weather in London tomorrow will be much colder than today'

