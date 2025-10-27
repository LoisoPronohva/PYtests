import pytest
from rest_framework import status
from rest_framework.test import APIClient, APIRequestFactory
from django.urls import reverse
from students.models import Course
from students.views import CoursesViewSet


@pytest.mark.django_db
class TestCoursesAPI:

    def test_retrieve_course(self, api_client, course_factory):
        """Проверка получения первого курса (retrieve-логика)"""
        #Создаем курс через фабрику
        course = course_factory()

        #Делаем запрос через тестовый клиент
        url = reverse('courses-detail', args=[course.id])
        response = api_client.get(url)

        #Проверяем код возврата
        assert response.status_code == status.HTTP_200_OK
        assert response.data['id'] == course.id
        assert response.data['name'] == course.name

    def test_list_courses(self, api_client, course_factory):

        #Создаем курсы через фабрику
        courses = course_factory(_quantity=3)

        #Делаем запрос
        url = reverse('courses-list')
        response = api_client.get(url)

        #Проверяем код возврата и результат
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 3

        #Вернулись именно созданные курсы
        course_ids = {course.id for course in courses}
        response_ids = {course['id'] for course in response.data}
        assert course_ids == response_ids

    def test_filter_courses_by_id(self, api_client, course_factory):

        #Создаем курсы через фабрику
        courses = course_factory(_quantity=3)
        target_course = courses[1]

        #Передаем курс в фильтр
        url = reverse('courses-list')
        response = api_client.get(url, {'id': target_course.id})

        #Проверяем результат запроса с фильтром
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['id'] == target_course.id
        assert response.data[0]['name'] == target_course.name

    def test_filter_courses_by_name(self, api_client, course_factory):

        #Создаем курсы с разными именами
        course1 = course_factory(name='Python Programming')
        course2 = course_factory(name='Web Development')
        course3 = course_factory(name='Data Science')

        #Фильтруем по полному имени по точному совпадению
        url = reverse('courses-list')
        response = api_client.get(url, {'name': 'Python Programming'})

        #Проверяем результат
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['id'] == course1.id
        assert response.data[0]['name'] == 'Python Programming'

    def test_create_course(self, api_client):

        #JSON-данные
        course_data = {
            'name': 'New Test Course'
        }

        #Создаем курс
        url = reverse('courses-list')
        response = api_client.post(url, course_data, format='json')

        #Проверяем код возврата и данные
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['name'] == course_data['name']

        #Проверяем, что курс создан
        assert Course.objects.filter(name='New Test Course').exists()

    def test_update_course(self, api_client, course_factory):

        #Через фабрику создаем курс
        course = course_factory(name='Old Name')

        #Данные для обновления
        update_data = {
            'name': 'Updated Course Name'
        }

        #Используем APIRequestFactory
        factory = APIRequestFactory()
        url = reverse('courses-detail', args=[course.id])

        #PATCH запрос
        request = factory.patch(url, update_data, format='json')

        #Получаем
        view = CoursesViewSet.as_view({'patch': 'partial_update'})
        response = view(request, pk=course.id)

        #Проверяем код возврата
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'Updated Course Name'

        #Проверяем, курс в базе
        course.refresh_from_db()
        assert course.name == 'Updated Course Name'

    def test_delete_course(self, api_client, course_factory):

        #Создаем курс через фабрику
        course = course_factory()
        course_id = course.id

        #Удаляем курс
        url = reverse('courses-detail', args=[course_id])
        response = api_client.delete(url)

        #Проверяем код возврата
        assert response.status_code == status.HTTP_204_NO_CONTENT

        #Проверяем, удален из базы
        assert not Course.objects.filter(id=course_id).exists()