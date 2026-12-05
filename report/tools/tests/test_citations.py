# Kiem thu trich dan theo chuan IEEE
import pytest

from report.tools.citations import CitationRegistry, compress_numbers, format_ieee

REFS = {k: {"id": k, "type": "web", "authors": [k.upper()], "title": k, "year": 2020} for k in "abcd"}


def test_order_of_first_appearance():
    reg = CitationRegistry(REFS)
    assert reg.cite(["b"]) == "[1]"
    assert reg.cite(["a", "b"]) == "[1], [2]"
    assert reg.cite(["c"]) == "[3]"
    assert [r["id"] for r in reg.ordered()] == ["b", "a", "c"]


def test_range_compression():
    assert compress_numbers([1, 2, 3, 5]) == "[1]–[3], [5]"
    assert compress_numbers([2, 1]) == "[1], [2]"
    assert compress_numbers([7]) == "[7]"


def test_uncited_reference_raises():
    reg = CitationRegistry(REFS)
    reg.cite(["a", "b", "c"])
    with pytest.raises(ValueError, match="d"):
        reg.check_all_cited()


def test_missing_reference_raises():
    reg = CitationRegistry(REFS)
    with pytest.raises(KeyError, match="khong_co"):
        reg.cite(["khong_co"])


def test_ieee_format_examples():
    conf = {"type": "conference", "authors": ["R. Agrawal", "T. Imieliński", "A. Swami"],
            "title": "Mining association rules between sets of items in large databases",
            "venue": "Proc. ACM SIGMOD Int. Conf. Management of Data", "address": "Washington, DC, USA",
            "year": 1993, "pages": "207–216", "doi": "10.1145/170035.170072"}
    assert format_ieee(conf, 1) == (
        '[1] R. Agrawal, T. Imieliński, and A. Swami, “Mining association rules between sets of items '
        'in large databases,” in *Proc. ACM SIGMOD Int. Conf. Management of Data*, Washington, DC, USA, '
        '1993, pp. 207–216, doi: 10.1145/170035.170072.')
    journal = {"type": "journal", "authors": ["G. Adomavicius", "A. Tuzhilin"],
               "title": "Toward the next generation of recommender systems: A survey of the state-of-the-art and possible extensions",
               "venue": "IEEE Trans. Knowl. Data Eng.", "volume": "17", "issue": "6", "pages": "734–749",
               "year": 2005, "doi": "10.1109/TKDE.2005.99"}
    assert format_ieee(journal, 2) == (
        '[2] G. Adomavicius and A. Tuzhilin, “Toward the next generation of recommender systems: A survey '
        'of the state-of-the-art and possible extensions,” *IEEE Trans. Knowl. Data Eng.*, vol. 17, no. 6, '
        'pp. 734–749, 2005, doi: 10.1109/TKDE.2005.99.')
    book = {"type": "book", "authors": ["J. Han", "M. Kamber", "J. Pei"],
            "title": "Data Mining: Concepts and Techniques", "edition": "3rd",
            "address": "Waltham, MA, USA", "publisher": "Morgan Kaufmann", "year": 2011}
    assert format_ieee(book, 3) == (
        "[3] J. Han, M. Kamber, and J. Pei, *Data Mining: Concepts and Techniques*, 3rd ed. "
        "Waltham, MA, USA: Morgan Kaufmann, 2011.")
    web = {"type": "web", "authors": ["Instacart"], "title": "The Instacart Online Grocery Shopping Dataset 2017",
           "venue": "Kaggle", "year": 2017, "accessed": "Oct. 5, 2026",
           "url": "https://www.kaggle.com/c/instacart-market-basket-analysis/data"}
    assert format_ieee(web, 4) == (
        '[4] Instacart, “The Instacart Online Grocery Shopping Dataset 2017,” Kaggle, 2017. '
        'Accessed: Oct. 5, 2026. [Online]. Available: https://www.kaggle.com/c/instacart-market-basket-analysis/data')


def test_ieee_title_with_question_mark_and_editors():
    conf = {"type": "conference", "authors": ["M. Ferrari Dacrema", "P. Cremonesi", "D. Jannach"],
            "title": "Are we really making much progress?", "venue": "Proc. ACM RecSys", "year": 2019,
            "pages": "101–109"}
    assert format_ieee(conf, 5).startswith('[5] M. Ferrari Dacrema, P. Cremonesi, and D. Jannach, '
                                           '“Are we really making much progress?” in *Proc. ACM RecSys*')
    book = {"type": "book", "authors": ["F. Ricci", "L. Rokach", "B. Shapira"], "editors": True,
            "title": "Recommender Systems Handbook", "edition": "3rd", "address": "New York, NY, USA",
            "publisher": "Springer", "year": 2022}
    assert format_ieee(book, 6) == ("[6] F. Ricci, L. Rokach, and B. Shapira, Eds., *Recommender Systems "
                                    "Handbook*, 3rd ed. New York, NY, USA: Springer, 2022.")
