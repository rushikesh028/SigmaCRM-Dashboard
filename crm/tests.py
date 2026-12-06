from django.test import TestCase
from django.contrib.auth.models import User
from crm.models import Organization,Profile,Lead,AutomationRule,AutomationExecution
from crm.services.conversion import convert_lead
from crm.services.automation import run_lead_automations
class CoreWorkflowTests(TestCase):
    def setUp(self):
        self.org=Organization.objects.create(name='Test Org',slug='test-org')
        self.user=User.objects.create_user(username='owner',password='StrongPass123!')
        Profile.objects.update_or_create(user=self.user,defaults={'organization':self.org,'role':'admin'})
        self.lead=Lead.objects.create(organization=self.org,full_name='Jane Doe',company='Acme',email='jane@example.test',source='website',created_by=self.user)
    def test_conversion_repeat_safe(self):
        contact,company,_=convert_lead(lead=self.lead,user=self.user)
        self.lead.refresh_from_db()
        self.assertEqual(self.lead.status,'converted')
        contact2,company2,_=convert_lead(lead=self.lead,user=self.user)
        self.assertEqual(contact.pk,contact2.pk); self.assertEqual(company.pk,company2.pk)
    def test_automation_task_and_execution(self):
        rule=AutomationRule.objects.create(organization=self.org,name='Website followup',trigger='lead_created',condition_source='website',action='create_task',task_title='Call lead',created_by=self.user)
        self.assertEqual(len(run_lead_automations(self.lead,'lead_created',self.user)),1)
        self.assertEqual(AutomationExecution.objects.filter(rule=rule,lead=self.lead).count(),1)
        self.assertTrue(self.lead.tasks.filter(title='Call lead').exists())
