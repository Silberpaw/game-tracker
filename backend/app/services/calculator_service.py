from math import sqrt

class CalculatorService:
    @staticmethod
    def knight_power(strength_talents, level, book_bonus):
        return strength_talents * level * 20 + 100 * sqrt(book_bonus)

    @staticmethod
    def talent_bonus(talent_stars, level):
        return talent_stars / 10 * (100 + 3 * (level - 1) + (level - 1)**2)

    @staticmethod
    def lover_power(charm, ballroom=True):
        return (67 if ballroom else 3) * charm * (charm + 100) / 1000
