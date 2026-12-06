from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from crm.models import AutomationRule,AutomationExecution,Task,Activity,CRMNotification

@transaction.atomic
def run_lead_automations(lead,trigger,actor=None):
    rules=AutomationRule.objects.select_for_update().filter(organization=lead.organization,trigger=trigger,is_active=True).select_related('assign_to')
    done=[]
    for rule in rules:
        if rule.condition_source and rule.condition_source!=lead.source: continue
        if rule.condition_status and rule.condition_status!=lead.status: continue
        if AutomationExecution.objects.filter(rule=rule,lead=lead).exists(): continue
        try:
            if rule.action in ('assign_user','assign_and_task') and rule.assign_to_id: lead.assigned_to=rule.assign_to
            if rule.action=='set_status' and rule.target_status: lead.status=rule.target_status
            lead.save(update_fields=['assigned_to','status','updated_at'])
            if rule.action in ('create_task','assign_and_task'):
                task=Task.objects.create(organization=lead.organization,title=rule.task_title or f'Follow up with {lead.full_name}',
                    description=f'Created by automation: {rule.name}',assigned_to=lead.assigned_to or rule.assign_to,
                    lead=lead,due_date=timezone.now()+timedelta(days=rule.task_due_days),priority='medium',created_by=actor)
                Activity.objects.create(lead=lead,activity_type='task',subject=f'Automation created task: {task.title}',performed_by=actor)
            recipient=lead.assigned_to or rule.assign_to
            if recipient: CRMNotification.objects.create(organization=lead.organization,recipient=recipient,
                title=f'Automation: {rule.name}',message=f'Rule executed for {lead.full_name}.')
            done.append(AutomationExecution.objects.create(rule=rule,lead=lead,status='success',message='Actions completed.'))
        except Exception as exc:
            AutomationExecution.objects.create(rule=rule,lead=lead,status='failed',message=str(exc)[:1000])
    return done
