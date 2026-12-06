from django.db import transaction
from django.utils import timezone
from crm.models import Lead,Contact,Company,Deal,Activity

@transaction.atomic
def convert_lead(*,lead,user,create_deal=False,deal_title='',deal_value=0):
    lead=Lead.objects.select_for_update().select_related('organization').get(pk=lead.pk)
    if lead.status=='converted' and lead.converted_contact_id:
        return lead.converted_contact,lead.converted_company,None
    org=lead.organization
    company=None
    if lead.company:
        company=Company.objects.filter(organization=org,name__iexact=lead.company).first()
        if not company:
            company=Company.objects.create(organization=org,name=lead.company,industry=lead.industry,
                                           location=lead.location,owner=lead.assigned_to or user)
    contact=Contact.objects.filter(organization=org,email__iexact=lead.email).first()
    if not contact:
        contact=Contact.objects.create(organization=org,full_name=lead.full_name,company=lead.company,
            company_record=company,email=lead.email,phone=lead.phone,location=lead.location,lead=lead,created_by=user)
    deal=None
    if create_deal:
        deal=Deal.objects.create(organization=org,title=deal_title or f'{lead.company or lead.full_name} Opportunity',
            lead=lead,contact=contact,value=deal_value or 0,stage='new',assigned_to=lead.assigned_to or user,created_by=user)
    lead.status='converted'; lead.converted_at=timezone.now(); lead.converted_by=user
    lead.converted_contact=contact; lead.converted_company=company
    lead.save(update_fields=['status','converted_at','converted_by','converted_contact','converted_company','updated_at'])
    Activity.objects.create(lead=lead,activity_type='status_change',subject=f'Lead converted by {user.username}',
        description=f'Contact #{contact.pk}',performed_by=user)
    return contact,company,deal
