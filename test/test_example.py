import  pytest
from sqlalchemy import Boolean


def test_equal_or_not_equal () :
    assert  3 == 3
    assert  4 == 4


class Student:

    def __init__(self , first_name  :str , age :int , college :bool , year : int) :
        self.first_name = first_name
        self.age = age
        self.college = college
        self.year = year



def test_student_init () :
    p = Student("Ahmed" ,  33, "UC" , 3)
    assert  p.first_name   == "Ahmed"  ,"first name is ahmed"
    assert p.age ==  33 , "age is 33"
