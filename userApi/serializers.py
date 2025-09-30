from rest_framework import serializers
from admin_app.models import Task 

class TaskSerializers(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id','title','description','assigned_to','assigned_to_id','due_date','status','completion_report','worked_hours','created_at','updated_at']
        read_only_fields = ['completion_report','worked_hours']


class TaskUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Task
        fields = ['status','completion_report','worked_hours']
