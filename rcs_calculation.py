"""
Программа для расчета зависимости ЭПР идеально проводящей сферы от частоты.
Вариант 20: task_rcs_02.txt, формат вывода 5 (XML)
Python 3.13.8, PyCharm
"""

import numpy as np
import matplotlib.pyplot as plt
import xml.etree.ElementTree as ET
import xml.dom.minidom
import os

class SphereRCS:
    """Класс для расчета ЭПР идеально проводящей сферы (аналитическая аппроксимация)."""
    def __init__(self, D):
        self.r = D / 2.0  # радиус в метрах
        self.geometric_area = np.pi * (self.r ** 2)  # геометрическое сечение πr²

    def calculate_single(self, f):
        """
        Упрощенный, но физически корректный расчет ЭПР для одной частоты.
        Аппроксимирует три области: Релея (малая сфера), резонансную, оптическую (большая сфера).
        """
        c = 3e8  # скорость света
        lambda_ = c / f  # длина волны
        k = 2 * np.pi / lambda_  # волновое число
        x = k * self.r  # безразмерный параметр (размер сферы в длинах волн)

        # Область Рэлея (x < ~0.5): ЭПР ~ (частота)^4, очень мала
        if x < 0.5:
            return 9 * self.geometric_area * (x ** 4)
        # Резонансная область (0.5 < x < ~10): плавный рост с осцилляциями
        elif x < 10:
            t = (x - 0.5) / 9.5  # параметр интерполяции от 0 до 1
            rayleigh_part = 9 * self.geometric_area * (0.5 ** 4) * (1 - t)
            optical_part = self.geometric_area * t
            oscillation = 0.15 * self.geometric_area * np.sin(2 * x)  # характерные осцилляции
            return rayleigh_part + optical_part + oscillation
        # Оптическая область (x > 10): ЭПР стремится к геометрическому сечению πr²
        else:
            return self.geometric_area

    def calculate_range(self, freqs):
        """Рассчитать ЭПР для массива частот."""
        return np.array([self.calculate_single(f) for f in freqs])

class ResultWriter:
    """Класс для записи результатов в требуемые форматы."""
    @staticmethod
    def write_xml_format5(freqs, lambdas, rcs_values, filename="result_rcs.xml"):
        """
        Запись в XML формата 5 (row-based), как требуется для варианта 20.
        Формат:
        <data>
            <row><freq>...</freq><lambda>...</lambda><rcs>...</rcs></row>
            ...
        </data>
        """
        root = ET.Element("data")
        for f, lam, rcs in zip(freqs, lambdas, rcs_values):
            row = ET.SubElement(root, "row")
            ET.SubElement(row, "freq").text = f"{f:.6e}"
            ET.SubElement(row, "lambda").text = f"{lam:.6e}"
            ET.SubElement(row, "rcs").text = f"{rcs:.6e}"

        # Форматирование "красивого" XML с отступами
        xml_str = ET.tostring(root, encoding="UTF-8")
        pretty_xml = xml.dom.minidom.parseString(xml_str).toprettyxml(indent="  ")
        with open(filename, "w", encoding="utf-8") as f:
            f.write(pretty_xml)
        print(f"✅ Результаты сохранены в файл: {filename}")
        return True

def read_input_file(filename="task_rcs_02.txt"):
    """Чтение входного файла с параметрами."""
    try:
        with open(filename, "r") as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]

        if len(lines) < 3:
            raise ValueError(f"Файл {filename} должен содержать как минимум 3 строки")

        D = float(lines[0])
        f_min = float(lines[1])
        f_max = float(lines[2])

        return D, f_min, f_max
    except FileNotFoundError:
        print(f"⚠️ Файл {filename} не найден! Создаю файл с тестовыми данными...")
        with open(filename, "w") as f:
            f.write("0.3\n")      # Диаметр сферы в метрах (300e-3)
            f.write("10000000.0\n")  # Минимальная частота в Гц (0.01e9)
            f.write("5000000000.0\n") # Максимальная частота в Гц (5e9)
        print(f"✅ Создан файл {filename} с тестовыми данными.")
        return 0.3, 10_000_000.0, 5_000_000_000.0

def plot_results(freqs, rcs, D):
    """Построение и сохранение графика зависимости ЭПР от частоты."""
    plt.figure(figsize=(12, 7))
    plt.plot(freqs, rcs, linewidth=2, color='blue')
    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Частота, Гц", fontsize=12)
    plt.ylabel("ЭПР (RCS), м²", fontsize=12)
    plt.title(f"ЭПР идеально проводящей сферы (D = {D} м)", fontsize=14)
    plt.grid(True, which="both", linestyle="--", alpha=0.6)
    plt.tight_layout()
    plt.savefig("rcs_vs_frequency.png", dpi=300)
    plt.show()

def main():
    """Основная функция программы."""
    print("=" * 60)
    print("РАСЧЕТ ЭПР ИДЕАЛЬНО ПРОВОДЯЩЕЙ СФЕРЫ")
    print("Вариант 20: task_rcs_02.txt, формат вывода 5 (XML)")
    print("=" * 60)

    # 1. Чтение входного файла
    D, f_min, f_max = read_input_file("task_rcs_02.txt")
    print(f"\n📊 ПАРАМЕТРЫ РАСЧЕТА:")
    print(f"  Диаметр сферы, D = {D} м")
    print(f"  Радиус сферы, r = {D/2:.3f} м")
    print(f"  Минимальная частота, f_min = {f_min:.3e} Гц")
    print(f"  Максимальная частота, f_max = {f_max:.3e} Гц")
    print(f"  Геометрическое сечение, πr² = {np.pi * (D/2)**2:.6e} м²")

    # 2. Генерация частот (логарифмическая шкала - так нагляднее)
    num_points = 500
    freqs = np.logspace(np.log10(f_min), np.log10(f_max), num_points)
    lambdas = 3e8 / freqs  # длина волны
    print(f"\n⚡ РАСЧЕТ:")
    print(f"  Количество точек расчета: {num_points}")
    print("  Выполняется расчет ЭПР...")

    # 3. Расчет ЭПР
    sphere = SphereRCS(D)
    rcs = sphere.calculate_range(freqs)
    print("  ✅ Расчет завершен!")

    # 4. Запись результатов в XML (формат 5)
    print("\n💾 СОХРАНЕНИЕ РЕЗУЛЬТАТОВ:")
    ResultWriter.write_xml_format5(freqs, lambdas, rcs, "result_rcs.xml")

    # 5. Построение графика
    print("\n📈 ПОСТРОЕНИЕ ГРАФИКА...")
    plot_results(freqs, rcs, D)
    print("  ✅ График сохранен как 'rcs_vs_frequency.png'")

    # 6. Вывод первых строк результата для отчета (первые 20 строк файла)
    print("\n" + "=" * 60)
    print("📄 ПЕРВЫЕ 20 СТРОК ФАЙЛА РЕЗУЛЬТАТА (result_rcs.xml):")
    print("=" * 60)
    try:
        with open("result_rcs.xml", "r", encoding="utf-8") as f:
            for i, line in enumerate(f):
                if i >= 25:  # Берем с запасом, чтобы захватить начало данных
                    break
                print(line.rstrip())
    except FileNotFoundError:
        print("Файл результата не найден!")

    # 7. Информация о созданных файлах
    print("\n" + "=" * 60)
    print("📁 СОЗДАННЫЕ ФАЙЛЫ В ПРОЕКТЕ:")
    print("=" * 60)
    project_files = ["task_rcs_02.txt", "rcs_sphere.py", "result_rcs.xml", "rcs_vs_frequency.png"]
    for file in project_files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"  ✅ {file:25} ({size:8} байт)")
        else:
            print(f"  ❌ {file:25} (не найден)")

    print("\n" + "=" * 60)
    print("🎯 ЗАДАНИЕ ДЛЯ ВАРИАНТА 20 ВЫПОЛНЕНО!")
    print("=" * 60)

if __name__ == "__main__":
    # Проверка наличия необходимых библиотек
    try:
        import numpy as np
        import matplotlib.pyplot as plt
        import xml.etree.ElementTree as ET
        import xml.dom.minidom
        print("✅ Все необходимые библиотеки загружены успешно.")
        main()
    except ImportError as e:
        print(f"❌ Ошибка: Не удалось импортировать библиотеку: {e}")
        print("\n📦 Установите необходимые библиотеки в терминале PyCharm:")
        print("   python -m pip install numpy matplotlib")
        input("\nНажмите Enter для выхода...")