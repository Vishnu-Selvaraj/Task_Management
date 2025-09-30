from django.shortcuts import render
from rest_framework.decorators import api_view,permission_classes
from django.views.decorators.csrf import csrf_exempt
from rest_framework.permissions import AllowAny,IsAdminUser,IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError
from django.contrib.auth import authenticate,login,logout
from admin_app.models import User,Task
from functools import wraps
from .serializers import TaskSerializers,TaskUpdateSerializer
from datetime import datetime

# Create your views here.

#Decorator to check token validation
def check_is_valid_token(func):
    @wraps(func)
    def innerFunc(request,*args, **kwargs):
        auth_header = request.headers.get('Authorization')

        if not auth_header:
            return Response({'error': 'Token required.'}, status=status.HTTP_401_UNAUTHORIZED)
        try:
            token = auth_header.split(' ')[1]  
            validated_token = JWTAuthentication().get_validated_token(token)
        except Exception as e:
            return Response({'error': 'Invalid or expired token'}, status=status.HTTP_401_UNAUTHORIZED)
        return func(request,*args, **kwargs)
    return innerFunc


def normalize_email(email):
    if email:
        email.strip().lower()
        return email

#User SignUp
@api_view(['POST'])
@permission_classes((AllowAny,))
def user_signup(request):
    try:
        name = request.data.get('name')
        email = request.data.get('email')
        password = request.data.get('password')

        validate_email = EmailValidator()

        if not name:
            return Response({'error':'Name field is required'},status=status.HTTP_400_BAD_REQUEST)
        elif not email:
            return Response({'error':'Please provide an email address in the proper format.'},status=status.HTTP_400_BAD_REQUEST)
        elif not password:
            return Response({'error':'password field is required'},status=status.HTTP_400_BAD_REQUEST)
        
        #Email format validation

        try:
            validate_email(email)
        except ValidationError as error:
            return Response({'error':error},status=status.HTTP_400_BAD_REQUEST)
        
        #Check whether email exists or not

        if User.objects.filter(email__exact = email).exists():
            return Response({'error':'Email already exists'},status = status.HTTP_400_BAD_REQUEST )
        else:
            email = normalize_email(email)
            newUser = User(first_name = name,email = email,username = email)
            newUser.set_password(password)
            newUser.save()
            return Response({'message':'Account created successfully'},status = status.HTTP_201_CREATED )
    except Exception as e:
        print('Error Occured in user_signup func',{e})

#USER LOGIN 
@api_view(['POST'])
@permission_classes((AllowAny,))
@csrf_exempt
def user_login(request):
    try:
        email = request.data.get('email')
        password = request.data.get('password')

        if not email:
            return Response({'error':'Email field is required.'},status=status.HTTP_400_BAD_REQUEST)
        elif not password:
            return Response({'error':'Password field is required.'},status=status.HTTP_400_BAD_REQUEST)
        
        user = authenticate(username = email,password = password)

        if not user:
            return Response({'error':'Invalid Credentials'},status=status.HTTP_401_UNAUTHORIZED) 
        else:
            # login(request,user)
            token = RefreshToken.for_user(user)
            return Response({'message':'Logged in successfully.','token':str(token.access_token)},status=status.HTTP_200_OK)
    except Exception as e:
        print('Error occured in user_login func',{e})

#GET USER ALL TASK
@api_view(['GET'])
@check_is_valid_token
def get_all_tasks(request):
    try:
        task_obj = Task.objects.filter(assigned_to_id=request.user.id)
        if not task_obj:
            return Response({'error':'No Tasks Found.'},status=status.HTTP_204_NO_CONTENT)
        else:
            serializer = TaskSerializers(task_obj, many=True)
            return Response({'data':serializer.data},status=status.HTTP_200_OK)
    except Exception as e:
        print('Error occured in get_all_tasks func',{e})

#UPDATE STATUS TASK
@api_view(['PUT'])
@check_is_valid_token
def update_status(request,id):
    try:
        status_req = request.data.get('status')
        completion_report = request.data.get('completion_report')
        worked_hours = request.data.get('worked_hours')

        print(request.data)
        if not status_req:
            return Response({'error':'status field required.'},status=status.HTTP_400_BAD_REQUEST)

        if status_req.lower() == 'completed' and not completion_report and not worked_hours:
            return Response({'error':'completion_report,worked_hours fields are required.'},status=status.HTTP_400_BAD_REQUEST)
        else:
            try:
                task_obj = Task.objects.get(pk=id, assigned_to_id=request.user.id)
            except Task.DoesNotExist:
                return Response({'error': 'No Tasks Found.'}, status=status.HTTP_404_NOT_FOUND)

            if not task_obj:
                return Response({'error':'No Tasks Found.'},status=status.HTTP_204_NO_CONTENT)
            else:
                serializer = TaskUpdateSerializer(task_obj,data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save(updated_at = datetime.now() )
                    return Response({'message':'Record Updated successfully'},status=status.HTTP_200_OK)
                else:
                    return Response({'error':serializer.errors},status=status.HTTP_409_CONFLICT)

    except Exception as e:
        print('Error occured in update_status func',{e})


#VIEW COMPLETION REPORT (Admin and Super admin)
@api_view(['GET'])
@check_is_valid_token
def get_completion_report(request,id):
    try:
        print(request.user.is_superuser)
        if request.user.is_superuser or request.user.is_admin:
            task_obj = Task.objects.filter(pk=id,status__iexact='completed')
            if not task_obj:
                return Response({'error':'Task Not Completed.'},status=status.HTTP_204_NO_CONTENT)
            else:
                serializer = TaskSerializers(task_obj, many=True)
                #Getting the completion_report and work_hours
                required_data = []
                for data in serializer.data:
                    required_data.append(
                        {
                         'completion_report':data.get('completion_report'),
                         'worked_hours': data.get('worked_hours'),
                        }
                    )
                return Response({'data':required_data},status=status.HTTP_200_OK)
        else:
            return Response({'message':"Access denied"},status=status.HTTP_401_UNAUTHORIZED)
    except Exception as e:
        print('Error occured in update_status func',{e})
