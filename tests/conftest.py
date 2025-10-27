import pytest
import os
from django.test import Client


@pytest.fixture(scope='session')
def django_db_setup():

    pass


@pytest.fixture
def api_client():
    return Client()


@pytest.fixture
def course_factory():
    from model_bakery import baker
    def factory(**kwargs):
        return baker.make('students.Course', **kwargs)
    return factory


@pytest.fixture
def student_factory():
    from model_bakery import baker
    def factory(**kwargs):
        return baker.make('students.Student', **kwargs)
    return factory