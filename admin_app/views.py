from django.shortcuts import render,redirect
from .models import User,Task
from datetime import datetime
from django.utils import timezone
from django.contrib import messages 
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required,user_passes_test
from django.db.models import Q

# Create your views here.

#check whether the user is superuser or not.
def check_is_superuser(user): 
    return user.is_superuser

def check_is_superuser_or_admin(user): 
    return user.is_superuser or user.is_admin

#LOGIN
def admin_login(request):

    email = request.POST.get('email')
    password = request.POST.get('password')

    if request.method == 'POST':
        if not email or not password:
            messages.error(request,'Please fill both the fields.')
            return redirect('/admin')
        else:
            user = authenticate(username = email , password = password)
            if user:
                if check_is_superuser_or_admin(user):
                    login(request,user)
                    messages.success(request,"logined successfully.")
                    return redirect('/admin/getAllUsers')
                else:
                    messages.error(request,"Sorry, you don't have permission to access this page")
                    return redirect('/admin')
            else:
                messages.error(request,'Invalid Credentials.')
                return redirect('/admin')
    return render(request,'auth_templates/Login.html')

#LOGOUT
def admin_logout(request):
    if request.method == 'GET':
        logout(request)
        print('loggned out')
        messages.success(request,'Logout successfully.')
        return redirect('/admin')

#Create User and ADMIN for only superAdmin
@login_required(login_url='/admin')
@user_passes_test(check_is_superuser,login_url='/admin')
def create_user(request):
    admin_layout_req = request.GET.get('key')
    try:
        if request.method == 'POST':
            first_name = request.POST.get('name')
            email = request.POST.get('email')
            password = request.POST.get('password')
            role = request.POST.get('role')
            print(request.POST)

            if not first_name or not email or not password:
                messages.error(request,'Please fill All the fields.')
                return redirect('/admin/createUsers')
            elif User.objects.filter(Q(email__iexact=email)| Q(username__iexact=email)).first():
                messages.error(request,'Email address already exists.')
                return redirect('/admin/createUsers')
            else:
                new_user = User()
                new_user.first_name = first_name
                new_user.email = email
                new_user.username=email
                new_user.set_password(password)
                if role == 'admin':
                    new_user.is_admin = True
                if role == 'superadmin':
                    new_user.is_superuser = True
                new_user.save()                
                messages.success(request,'User created successully.')
                return redirect('/admin/createUsers')
        return render(request,'superAdmin_layouts/createUser.html',context={'adminLayoutReq':admin_layout_req})
    except Exception as e:
        print('Error occured in create_user func',e)

#GET ALL USERS
@login_required(login_url='/admin')
@user_passes_test(check_is_superuser_or_admin,login_url='/admin')
def get_all_users(request):
    try:
        if request.user.is_superuser:
            users = User.objects.filter(is_admin=0,is_superuser=0)
        if request.user.is_admin:
            #Get only the users assigned to the request admin
            users = User.objects.filter(is_admin=0,is_superuser=0,assigned_admin=request.user)
        return render(request,'adminLayouts/ListUsers.html',context={"data":users,"req_user":request.user})
    except Exception as e:
        print('Error occured in get_all_users func',e)

#Update User and ADMIN Role for only superuser
@login_required(login_url='/admin')
@user_passes_test(check_is_superuser,login_url='/admin')
def update_user_role(request,user_id):
    try:
        admin_layout_req = request.GET.get('key')
        try:
            user = User.objects.get(pk=user_id)
            # print(user)
        except User.DoesNotExist:
            messages.success(request,'User Not Found.')
            return redirect('/admin/getAllUsers')
        
        if request.method == 'POST':
            role = request.POST.get('role')
            # print(request.POST)
            if role == 'admin':
                user.is_admin = True
                user.is_superuser = False
            if role == 'superadmin':
                user.is_superuser = True
                user.is_admin = False
            if role == 'user':
                user.is_superuser = False
                user.is_admin = False
            user.save()   
            messages.success(request,f'{user.first_name} {'admin' if admin_layout_req else 'user'} role updated successully.')
            return redirect(f'/admin/updateUserRole/{user_id}')
        return render(request,'superAdmin_layouts/updateUserRole.html',context={'user':user,'adminLayoutReq':admin_layout_req}) #Passing the adminLayoutReq for the back button UI to conditionally show and redirect to the pages according to it
    except Exception as e:
        print('Error occured in update_user_role func',e)

#Delete Users AND ADMINS
@login_required(login_url='/admin')
@user_passes_test(check_is_superuser,login_url='/admin')
def delete_users(request,user_id):
    try:
        admin_layout_req = request.GET.get('key')
        try:
            user = User.objects.get(pk=user_id)
            print(user)
        except User.DoesNotExist:
            messages.success(request,'User Not Found.')
            return redirect('/admin/getAllUsers')
        if request.method == 'POST':
            user.delete()
            if admin_layout_req:
                messages.success(request,f'{user.first_name} admin Deleted successfully.')
                return redirect('/admin/getAllAdmins')
            else:
                messages.success(request,f'{user.first_name} user Deleted successfully.')
                return redirect('/admin/getAllUsers')
        messages.error(request,'Unable to Delete.')
        return redirect('/admin/getAllUsers')
    except Exception as e:
        print('Error occured in delete_users func',e)

#View Users tasks
@login_required(login_url='/admin')
@user_passes_test(check_is_superuser_or_admin,login_url='/admin')
def get_users_all_tasks(request,user_id):
    try:
        user_tasks = Task.objects.filter(assigned_to=user_id).order_by('-created_at')
        print(user_tasks)
        return render(request,'adminLayouts/tasksList.html',context={"data":user_tasks})
    except Exception as e:
        print('Error occured in get_users_all_tasks func',e)

#View Users task report
@login_required(login_url='/admin')
@user_passes_test(check_is_superuser_or_admin,login_url='/admin')
def get_users_all_task_reports(request,user_id):
    try:
        user_task_report = Task.objects.filter(assigned_to=user_id,status__iexact='completed').order_by('-created_at')
        return render(request,'userLayouts/viewUsersTask.html',context={"data":user_task_report,'userId':user_id}) #passing userId for return back to the same user all task page
    except Exception as e:
        print('Error occured in get_users_all_task_reports func',e)

#ADD TASKS TO USERS
@login_required(login_url='/admin')
@user_passes_test(check_is_superuser_or_admin,login_url='/admin')
def create_task_to_user(request,user_id):
    try:
        user = User.objects.get(pk=user_id)
        if request.method == 'POST':
            print(user_id)
            title = request.POST.get('title')
            description = request.POST.get('description')
            due_date = request.POST.get('due_date')
            print(request.POST)

            if not title or not description or not due_date:
                return render(request,'adminLayouts/addTasks.html',context={"user_id":user.id,"error":'All fields required'})
            else:
                task = Task()
                task.title = title
                task.description = description
                task.due_date = due_date
                task.assigned_to = user
                task.status = 'PENDING'
                task.save()
                return render(request,'adminLayouts/addTasks.html',context={"user_id":user.id,'message':'Task Assigned successfully.'})
        return render(request,'adminLayouts/addTasks.html',context={"user_id":user.id})
    except Exception as e:
        print('Error occured in create_task_to_user func',e)

#Edit Task
@login_required(login_url='/admin')
@user_passes_test(check_is_superuser_or_admin,login_url='/admin')
def edit_task(request,task_id):
    try:
        try:
            task_data = Task.objects.get(pk=task_id)
            print(task_data.updated_at)
            formated_date = task_data.due_date.strftime("%Y-%m-%d")
        except Task.DoesNotExist:
            return render(request,'adminLayouts/ListUsers.html',context={"error":'Invalid User tasks.'})
        if request.method == 'POST':
            print(task_data)
            title = request.POST.get('title')
            description = request.POST.get('description')
            due_date = request.POST.get('due_date')
            status = request.POST.get('status')
            print(request.POST)

            if not title or not description or not due_date or not status:
                return render(request,'adminLayouts/editTasks.html',context={"error":'All fields required'})
            else:
                task_data.title = title
                task_data.description = description
                task_data.due_date = due_date
                task_data.status = status
                task_data.save()
                return render(request,'adminLayouts/editTasks.html',context={"data":task_data,'formated_due_date':formated_date,'message':'Task updated successfully.'})
        return render(request,'adminLayouts/editTasks.html',context={"data":task_data,'formated_due_date':formated_date})
    except Exception as e:
        print('Error occured in edit_task func',e)

#Delete User Tasks
@login_required(login_url='/admin')
@user_passes_test(check_is_superuser_or_admin,login_url='/admin')
def delete_user_task(request,task_id,user_id):
    try:
        print(task_id,user_id)
        try:
            user_task = Task.objects.get(pk=task_id,assigned_to=user_id)
        except Task.DoesNotExist:
            messages.success(request,f'Invalid user Task.')
            return redirect(f'/admin/getAllUsers')
        if request.method == 'GET':
            #check the request user is admin the only allowing to delete thier respective users report
            if request.user.is_admin:
                if request.user == user_task.assigned_to.assigned_admin:
                    user_task.delete()
                    messages.success(request,f'Task Deleted Successfully.')
                    return redirect(f'/admin/getUsersAllTask/{user_id}')
                else:
                    messages.warning(request,f'The user task not assigned you.')
                    return redirect(f'/admin/getUsersAllTask/{user_id}')
            else:
                user_task.delete()
                messages.success(request,f'Task deleted successfully.')
                return redirect(f'/admin/getUsersAllTask/{user_id}')
        messages.success(request,f'Unable to delete task.')
        return redirect(f'/admin/getUsersAllTask/{user_id}')
    except Exception as e:
        print('Error occured in delete_user_task func',e)

#Assign user to admin
@login_required(login_url='/admin')
@user_passes_test(check_is_superuser,login_url='/admin')
def assign_user_to_admin(request,user_id):
    try:
        try:
            user = User.objects.get(pk=user_id)
            print(user,'USERRRR')
            admin_list = User.objects.filter(is_admin=1)
            if not admin_list:
                messages.success(request,f'No admins Found')
                return redirect(f'/admin/assignAdmin/{user_id}')
        except User.DoesNotExist:
            messages.success(request,'User Not Found.')
            return redirect('/admin/getAllUsers')
        
        if request.method == 'POST':
            print(request.POST)
            #Fetching selected admin details 
            get_selected_admin = User.objects.get(pk=int(request.POST.get('admin_id')))
            user.assigned_admin = get_selected_admin
            user.save()                
            messages.success(request,f'{user.first_name} user assigned successully.')
            return redirect(f'/admin/getAllUsers')
        return render(request,'superAdmin_layouts/assignToAnAdmin.html',context={'adminData':admin_list,'user_instance':user})
    except Exception as e:
        print('Error occured in assign_user_to_admin func',e)

#GET ALL ADMINS
@login_required(login_url='/admin')
@user_passes_test(check_is_superuser,login_url='/admin')
def get_all_admins(request):
    try:
        admins = User.objects.filter(is_admin=1)
        return render(request,'superAdmin_layouts/ListAllAdmins.html',context={"data":admins,"req_user":request.user})
    except Exception as e:
        print('Error occured in get_all_users func',e)