import core


class StringCompiler:
    def __init__(self, regex):
        """
        Инициализация StringParser

        Args:
            regex: Регулярное выражение
        """

        self._regex = regex

    def compile(self, input_string) -> tuple:
        """
        Компиляция входной строки в код типа Ассемблер, используя ядро регулярного выражения, и его оптимизация

        Args:
            input_string (str): Входная строка для анализа
        Returns:
            Кортеж, содержащий:
                - Таблицу имён
                - Неоптимизированный код
                - Оптимизированный код
        """

        processor = core.ActionProcessor()
        regcore = core.RegexCore(self._regex, processor)

        # Проверка всей строки с помощью ДМПА
        regcore.validate(input_string)
        return processor.get_result() # name_table, unoptimized_code, optimized_code

