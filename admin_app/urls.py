from django.urls import path
from . import views

urlpatterns = [
    path('',views.admin_login,name='adminLogin'),
    path('/logout',views.admin_logout,name='adminLogout'),
    path('getAllUsers',views.get_all_users,name='getAllUsers'),
    path('getUsersAllTask/<int:user_id>',views.get_users_all_tasks,name='getUsersAllTask'),
    path('getUserReports/<int:user_id>',views.get_users_all_task_reports,name='getUserReports'),
    path('addTasks/<int:user_id>',views.create_task_to_user,name='addTasks'),
    path('editTasks/<int:task_id>',views.edit_task,name='editTasks'),
    path('deleteTasks/<int:task_id>/<int:user_id>',views.delete_user_task,name='deleteUserTask'),

    #superadmin
    path('createUsers',views.create_user,name='createUsers'),
    path('deleteUsers/<int:user_id>',views.delete_users,name='deleteUsers'),
    path('updateUserRole/<int:user_id>',views.update_user_role,name='updateUserRole'),
    path('assignAdmin/<int:user_id>',views.assign_user_to_admin,name='assignAdmin'),

    path('getAllAdmins',views.get_all_admins,name='getAllAdmins'),





    

]
