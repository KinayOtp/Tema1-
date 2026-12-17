
import math
import unittest
from dataclasses import dataclass, FrozenInstanceError


# Тесты по спецификации
class TestGeometry(unittest.TestCase):
    def test_distance(self):
        p, q = Point(1, 2), Point(4, 6)
        self.assertEqual(p.distance_to(p), 0)
        self.assertEqual(p.distance_to(q), 5)
        self.assertEqual(q.distance_to(p), p.distance_to(q))

    def test_point_shift(self):
        p = Point(1, 1)
        self.assertEqual(p.shift(Vector(2, -1)), Point(3, 0))
        self.assertEqual(p, Point(1, 1))

    def test_normalization(self):
        v = Vector(3, -4).normalized()
        self.assertAlmostEqual(v.dx, 0.6)
        self.assertAlmostEqual(v.dy, -0.8)
        self.assertAlmostEqual(math.hypot(v.dx, v.dy), 1)
        with self.assertRaises(ValueError):
            Vector(0, 0).normalized()

    def test_length_and_midpoint(self):
        a, b = Point(-1, 2), Point(2, 6)
        s = Segment(a, b)
        m = s.midpoint()
        self.assertEqual(s.length(), 5)
        self.assertEqual(m, Point(0.5, 4))
        self.assertEqual(a.distance_to(m), s.length() / 2)
        self.assertEqual(b.distance_to(m), s.length() / 2)
        self.assertEqual(Segment(b, a).length(), s.length())
        self.assertEqual(Segment(b, a).midpoint(), m)

    def test_coincident_endpoints(self):
        a = Point(2, -7)
        s = Segment(a, a)
        self.assertEqual(s.length(), 0)
        self.assertEqual(s.midpoint(), a)

    def test_segment_shift(self):
        s = Segment(Point(0, 0), Point(3, 4))
        t = s.shift(Vector(-2, 1))
        self.assertEqual(t, Segment(Point(-2, 1), Point(1, 5)))
        self.assertEqual(t.length(), s.length())
        self.assertEqual(s, Segment(Point(0, 0), Point(3, 4)))

    def test_immutable(self):
        p = Point(1, 2)
        for obj, field in [(p, 'x'), (Vector(1, 2), 'dy'), (Segment(p, p), 'a')]:
            with self.assertRaises(FrozenInstanceError):
                setattr(obj, field, 0)

    def test_invalid_coordinates(self):
        for cls in (Point, Vector):
            for bad in (True, '1', None):
                with self.assertRaises(TypeError):
                    cls(bad, 0)
            for bad in (math.inf, -math.inf, math.nan):
                with self.assertRaises(ValueError):
                    cls(0, bad)

    def test_invalid_arguments(self):
        p = Point(1, 2)
        v = Vector(0, 1)
        self.assertRaises(TypeError, Segment, v, p)
        self.assertRaises(TypeError, Segment, p, v)
        self.assertRaises(TypeError, p.distance_to, v)
        self.assertRaises(TypeError, p.shift, p)
        self.assertRaises(TypeError, Segment(p, p).shift, p)

    def test_large_numbers(self):
        p = Point(1e308, 0)
        self.assertEqual(Segment(p, p).midpoint(), p)
        self.assertRaises(OverflowError, p.distance_to, Point(-1e308, 0))
        self.assertRaises(OverflowError, p.shift, Vector(1e308, 0))


# Реализация
def coordinate(value):
    if type(value) not in (int, float):
        raise TypeError("Ожидается число int или float")
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("Координата должна быть конечной")
    return value


def checked(value):
    if not math.isfinite(value):
        raise OverflowError("Результат выходит за пределы float")
    return value


def average(x, y):
    # Если сумма переполняется, делим каждое слагаемое отдельно.
    total = x + y
    return total / 2 if math.isfinite(total) else x / 2 + y / 2


@dataclass(frozen=True)
class Vector:
    dx: float
    dy: float

    def __post_init__(self):
        object.__setattr__(self, "dx", coordinate(self.dx))
        object.__setattr__(self, "dy", coordinate(self.dy))

    def normalized(self) -> "Vector":
        scale = max(abs(self.dx), abs(self.dy))
        if scale == 0:
            raise ValueError("Нельзя нормировать нулевой вектор")
        # Масштабирование защищает от переполнения при вычислении нормы.
        x, y = self.dx / scale, self.dy / scale
        norm = math.hypot(x, y)
        return Vector(x / norm, y / norm)


@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def __post_init__(self):
        object.__setattr__(self, "x", coordinate(self.x))
        object.__setattr__(self, "y", coordinate(self.y))

    def distance_to(self, q: "Point") -> float:
        if not isinstance(q, Point):
            raise TypeError("Ожидается точка")
        return checked(math.hypot(q.x - self.x, q.y - self.y))

    def shift(self, v: Vector) -> "Point":
        if not isinstance(v, Vector):
            raise TypeError("Ожидается вектор")
        return Point(checked(self.x + v.dx), checked(self.y + v.dy))


@dataclass(frozen=True)
class Segment:
    a: Point
    b: Point

    def __post_init__(self):
        if not isinstance(self.a, Point) or not isinstance(self.b, Point):
            raise TypeError("Оба конца отрезка должны быть точками")

    def length(self) -> float:
        return self.a.distance_to(self.b)

    def midpoint(self) -> Point:
        return Point(average(self.a.x, self.b.x), average(self.a.y, self.b.y))

    def shift(self, v: Vector) -> "Segment":
        return Segment(self.a.shift(v), self.b.shift(v))


if __name__ == "__main__":
    segment = Segment(Point(0, 0), Point(3, 4))
    print("Отрезок:", segment)
    print("Длина:", segment.length())
    print("Середина:", segment.midpoint())
    print("После сдвига:", segment.shift(Vector(2, -1)), flush=True)
    unittest.main(verbosity=2)
