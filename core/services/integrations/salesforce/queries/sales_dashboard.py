from core.dto.request.salesforce import CompositeSOQLDto
from . import functions

# by source
SALESFORCE_MONTHLY_LEADS_PER_SOURCE_QUERY = """
  SELECT
    CALENDAR_YEAR(convertTimezone(CreatedDate))  year,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) month,
    LeadSource group_name,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    Classification__c in ('Sales Qualified Lead (SQL)', 'Marketing Qualified Lead (MQL)', 'Non Qualified Lead (NQL)')
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
    AND CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
  GROUP BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)),
    CALENDAR_MONTH(convertTimezone(CreatedDate)),
    LeadSource
  ORDER BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)) DESC,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) DESC,
    LeadSource,
    COUNT(Id) DESC
"""
SALESFORCE_MONTHLY_SALES_QUALIFIED_LEADS_PER_SOURCE_QUERY = """
  SELECT
    CALENDAR_YEAR(convertTimezone(CreatedDate))  year,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) month,
    LeadSource group_name,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    Classification__c in ('Sales Qualified Lead (SQL)')
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
    AND CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
  GROUP BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)),
    CALENDAR_MONTH(convertTimezone(CreatedDate)),
    LeadSource
  ORDER BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)) DESC,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) DESC,
    LeadSource,
    COUNT(Id) DESC
"""
SALESFORCE_MEETINGS_HELD_ON_LEADS_PER_SOURCE_QUERY = """
  SELECT
    CALENDAR_YEAR(convertTimezone(Meeting_Set__c))  year,
    CALENDAR_MONTH(convertTimezone(Meeting_Set__c)) month,
    LeadSource group_name,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    Meeting_Held__c = TRUE
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
    AND Meeting_Set__c >= {start_datetime}
    AND Meeting_Set__c <= {end_datetime}
  GROUP BY
    CALENDAR_YEAR(convertTimezone(Meeting_Set__c)),
    CALENDAR_MONTH(convertTimezone(Meeting_Set__c)),
    LeadSource
  ORDER BY
    CALENDAR_YEAR(convertTimezone(Meeting_Set__c)) DESC,
    CALENDAR_MONTH(convertTimezone(Meeting_Set__c)) DESC,
    LeadSource,
    COUNT(Id) DESC
"""
SALESFORCE_MONTHLY_COST_PROPOSALS_SENT_PER_SOURCE_QUERY = """
  SELECT
    CALENDAR_YEAR(Date_Requested__c)  year,
    CALENDAR_MONTH(Date_Requested__c) month,
    LeadSource group_name,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    Cost_Proposal_Sent__c = TRUE
    AND Existing_Customer__c = FALSE
    AND Date_Requested__c != null
    AND Date_Requested__c >= {start_date}
    AND Date_Requested__c <= {end_date}
  GROUP BY
    CALENDAR_YEAR(Date_Requested__c),
    CALENDAR_MONTH(Date_Requested__c),
    LeadSource
  ORDER BY
    CALENDAR_YEAR(Date_Requested__c) DESC,
    CALENDAR_MONTH(Date_Requested__c) DESC,
    LeadSource,
    COUNT(Id) DESC
"""
SALESFORCE_MONTHLY_CONVERTED_LEAD_PER_SOURCE_QUERY = """
  SELECT
    CALENDAR_YEAR(ConvertedDate)  year,
    CALENDAR_MONTH(ConvertedDate) month,
    LeadSource group_name,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    IsConverted = TRUE
    AND Date_Requested__c >= {start_date}
    AND Date_Requested__c <= {end_date}
  GROUP BY
    CALENDAR_YEAR(ConvertedDate),
    CALENDAR_MONTH(ConvertedDate),
    LeadSource
  ORDER BY
    CALENDAR_YEAR(ConvertedDate) DESC,
    CALENDAR_MONTH(ConvertedDate) DESC,
    LeadSource,
    COUNT(Id) DESC
"""
SALESFORCE_NEW_ACCOUNTS_WON_PER_SOURCE_QUERY = """
  SELECT
    CALENDAR_YEAR(New_Client_Email_Sent__c)  year,
    CALENDAR_MONTH(New_Client_Email_Sent__c) month,
    LeadSource group_name,
    COUNT(Id) group_value
  FROM Opportunity
  WHERE
    New_Client_Email_Sent__c >= {start_date}
    AND New_Client_Email_Sent__c <= {end_date}
  GROUP BY
    CALENDAR_YEAR(New_Client_Email_Sent__c),
    CALENDAR_MONTH(New_Client_Email_Sent__c),
    LeadSource
  ORDER BY
    CALENDAR_YEAR(New_Client_Email_Sent__c) DESC,
    CALENDAR_MONTH(New_Client_Email_Sent__c) DESC,
    LeadSource,
    COUNT(Id) DESC
"""
SALESFORCE_CLOSED_WON_DEALS_PER_SOURCE_QUERY = """
  SELECT
    CALENDAR_YEAR(Payment_Date__c)  year,
    CALENDAR_MONTH(Payment_Date__c) month,
    Opportunity__r.LeadSource group_name,
    COUNT_DISTINCT(Opportunity__r.Id) group_value
  FROM Payments__c
  WHERE
    Name LIKE '%(Initial Payment)%'
    AND Opportunity__r.CloseDate >= {start_date}
    AND Opportunity__r.CloseDate <= {end_date}
  GROUP BY
    CALENDAR_YEAR(Payment_Date__c),
    CALENDAR_MONTH(Payment_Date__c),
    Opportunity__r.LeadSource
  ORDER BY
    CALENDAR_YEAR(Payment_Date__c) DESC,
    CALENDAR_MONTH(Payment_Date__c) DESC,
    Opportunity__r.LeadSource,
    COUNT_DISTINCT(Opportunity__r.Id) DESC
"""
SALESFORCE_CLOSED_WON_FTES_PER_SOURCE_QUERY = """
  SELECT
    CALENDAR_YEAR(CloseDate)  year,
    CALENDAR_MONTH(CloseDate) month,
    LeadSource group_name,
    SUM(Current_Number_of_Seats__c) group_value
  FROM Opportunity
  WHERE
    StageName = 'Closed Won'
    AND CloseDate >= {start_date}
    AND CloseDate <= {end_date}
  GROUP BY
    CALENDAR_YEAR(CloseDate),
    CALENDAR_MONTH(CloseDate),
    LeadSource
  ORDER BY
    CALENDAR_YEAR(CloseDate) DESC,
    CALENDAR_MONTH(CloseDate) DESC,
    LeadSource,
    SUM(Current_Number_of_Seats__c) DESC
"""

# by reports
SALESFORCE_DEAL_FALLOUT_REPORT_BY_LOSS_REASON_QUERY = """
  SELECT
    Loss_Reason__c group_name,
    COUNT(Id) group_value
  FROM Opportunity
  WHERE
    CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
    AND StageName = 'Closed Lost'
  GROUP BY
    Loss_Reason__c
  ORDER BY
    Loss_Reason__c DESC,
    COUNT(Id) DESC
"""
# by sales rep
SALESFORCE_MONTHLY_LEADS_PER_REP_QUERY = """
  SELECT
    CALENDAR_YEAR(convertTimezone(CreatedDate))  year,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) month,
    Owner.Name group_name,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    Classification__c in ('Sales Qualified Lead (SQL)', 'Marketing Qualified Lead (MQL)', 'Non Qualified Lead (NQL)')
    AND CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
  GROUP BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)),
    CALENDAR_MONTH(convertTimezone(CreatedDate)),
    Owner.Name
  ORDER BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)) DESC,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) DESC,
    Owner.Name DESC,
    COUNT(Id) DESC
    """
SALESFORCE_MONTHLY_SALES_QUALIFIED_LEADS_PER_REP_QUERY = """
  SELECT
    CALENDAR_YEAR(convertTimezone(CreatedDate))  year,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) month,
    Owner.Name group_name,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    Classification__c in ('Sales Qualified Lead (SQL)')
    AND CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
  GROUP BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)),
    CALENDAR_MONTH(convertTimezone(CreatedDate)),
    Owner.Name
  ORDER BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)) DESC,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) DESC,
    Owner.Name DESC,
    COUNT(Id) DESC
    """
SALESFORCE_MEETINGS_HELD_ON_LEADS_PER_REP_QUERY = """
  SELECT
    CALENDAR_YEAR(convertTimezone(Meeting_Set__c))  year,
    CALENDAR_MONTH(convertTimezone(Meeting_Set__c)) month,
    Owner.Name group_name,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    Meeting_Held__c = TRUE
    AND Classification__c in ('Sales Qualified Lead (SQL)')
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
    AND Meeting_Set__c >= {start_datetime}
    AND Meeting_Set__c <= {end_datetime}
    AND Status != ''
  GROUP BY
    CALENDAR_YEAR(convertTimezone(Meeting_Set__c)),
    CALENDAR_MONTH(convertTimezone(Meeting_Set__c)),
    Owner.Name
  ORDER BY
    CALENDAR_YEAR(convertTimezone(Meeting_Set__c)) DESC,
    CALENDAR_MONTH(convertTimezone(Meeting_Set__c)) DESC,
    Owner.Name DESC,
    COUNT(Id) DESC
"""
SALESFORCE_MONTHLY_COST_PROPOSALS_SENT_PER_REP_QUERY = """
  SELECT
    CALENDAR_YEAR(Date_Requested__c)  year,
    CALENDAR_MONTH(Date_Requested__c) month,
    Owner.Name group_name,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    Cost_Proposal_Sent__c = TRUE
    AND Existing_Customer__c = FALSE
    AND Date_Requested__c != null
    AND Date_Requested__c >= {start_date}
    AND Date_Requested__c <= {end_date}
  GROUP BY
    CALENDAR_YEAR(Date_Requested__c),
    CALENDAR_MONTH(Date_Requested__c),
    Owner.Name
  ORDER BY
    CALENDAR_YEAR(Date_Requested__c) DESC,
    CALENDAR_MONTH(Date_Requested__c) DESC,
    Owner.Name,
    COUNT(Id) DESC
"""
SALESFORCE_MONTHLY_CONVERTED_LEAD_BY_REP_QUERY = """
  SELECT
    CALENDAR_YEAR(ConvertedDate)  year,
    CALENDAR_MONTH(ConvertedDate) month,
    Owner.Name group_name,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    IsConverted = TRUE
    AND Date_Requested__c >= {start_date}
    AND Date_Requested__c <= {end_date}
  GROUP BY
    CALENDAR_YEAR(ConvertedDate),
    CALENDAR_MONTH(ConvertedDate),
    Owner.Name
  ORDER BY
    CALENDAR_YEAR(ConvertedDate) DESC,
    CALENDAR_MONTH(ConvertedDate) DESC,
    Owner.Name DESC,
    COUNT(Id) DESC
"""
SALESFORCE_NEW_ACCOUNTS_WON_PER_REP_QUERY = """
  SELECT
    CALENDAR_YEAR(New_Client_Email_Sent__c)  year,
    CALENDAR_MONTH(New_Client_Email_Sent__c) month,
    Owner.Name group_name,
    COUNT(Id) group_value
  FROM Opportunity
  WHERE
    New_Client_Email_Sent__c >= {start_date}
    AND New_Client_Email_Sent__c <= {end_date}
  GROUP BY
    CALENDAR_YEAR(New_Client_Email_Sent__c),
    CALENDAR_MONTH(New_Client_Email_Sent__c),
    Owner.Name
  ORDER BY
    CALENDAR_YEAR(New_Client_Email_Sent__c) DESC,
    CALENDAR_MONTH(New_Client_Email_Sent__c) DESC,
    Owner.Name DESC,
    COUNT(Id) DESC
"""
SALESFORCE_CLOSED_WON_DEALS_PER_REP_QUERY = """
  SELECT
    CALENDAR_YEAR(Date_Requested__c)  year,
    CALENDAR_MONTH(Date_Requested__c)  month,
    Owner.Name group_name,
    COUNT(Id) group_value
  FROM Opportunity
  WHERE
    CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
    AND StageName = 'Closed Won'
  GROUP BY
    CALENDAR_YEAR(Date_Requested__c),
    CALENDAR_MONTH(Date_Requested__c),
    Owner.Name
  ORDER BY
    CALENDAR_YEAR(Date_Requested__c) DESC,
    CALENDAR_MONTH(Date_Requested__c) DESC,
    Owner.Name DESC,
    COUNT(Id) DESC
"""
SALESFORCE_CLOSED_WON_FTES_PER_REP_QUERY = """
  SELECT
    CALENDAR_YEAR(CloseDate)  year,
    CALENDAR_MONTH(CloseDate) month,
    Owner.Name group_name,
    SUM(Current_Number_of_Seats__c) group_value
  FROM Opportunity
  WHERE
    StageName = 'Closed Won'
    AND CloseDate >= {start_date}
    AND CloseDate <= {end_date}
  GROUP BY
    CALENDAR_YEAR(CloseDate),
    CALENDAR_MONTH(CloseDate),
    Owner.Name
  ORDER BY
    CALENDAR_YEAR(CloseDate) DESC,
    CALENDAR_MONTH(CloseDate) DESC,
    Owner.Name DESC,
    SUM(Current_Number_of_Seats__c) DESC
"""

# total counts
SALESFORCE_TOTAL_COUNT_OF_LEADS_QUERY = """
  SELECT
    COUNT(Id) value
  FROM Lead
  WHERE
    Classification__c in ('Sales Qualified Lead (SQL)', 'Marketing Qualified Lead (MQL)', 'Non Qualified Lead (NQL)')
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
    AND CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
"""
SALESFORCE_TOTAL_COUNT_OF_SALES_QUALIFIED_LEADS_QUERY = """
  SELECT
    COUNT(Id) value
  FROM Lead
  WHERE
    Classification__c in ('Sales Qualified Lead (SQL)')
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
    AND CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
"""
SALESFORCE_TOTAL_NUMBER_OF_MEETINGS_HELD_QUERY = """
  SELECT
    COUNT(Id) value
  FROM Lead
  WHERE
    Classification__c in ('Sales Qualified Lead (SQL)')
    AND Meeting_Held__c = TRUE
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
    AND CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
"""
SALESFORCE_TOTAL_NUMBER_OF_COST_PROPOSAL_QUERY = """
  SELECT
    COUNT(Id) value
  FROM Lead
  WHERE
    Classification__c in ('Sales Qualified Lead (SQL)')
    AND Cost_Proposal_Sent__c = TRUE
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
    AND CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
"""
SALESFORCE_TOTAL_INITIAL_AMOUNT_OF_CLOSED_WON_QUERY = """
  SELECT
    SUM(Amount_Paid__c) value
  FROM Payments__c
  WHERE
    Name LIKE '%(Initial Payment)%'
    AND Payment_Date__c >= {start_date}
    AND Payment_Date__c <= {end_date}
"""

# pipeline summary
SALESFORCE_TOTAL_MONTHLY_LEADS_QUERY = """
  SELECT
    COUNT(Id) group_value,
    CALENDAR_YEAR(convertTimezone(CreatedDate))  year,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) month
  FROM Lead
  WHERE
    Classification__c in ('Sales Qualified Lead (SQL)', 'Marketing Qualified Lead (MQL)', 'Non Qualified Lead (NQL)')
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
    AND CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
  GROUP BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)),
    CALENDAR_MONTH(convertTimezone(CreatedDate))
  ORDER BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)) DESC,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) DESC,
    COUNT(Id) DESC
"""
SALESFORCE_TOTAL_MONTHLY_SALES_QUALIFIED_LEADS_QUERY = """
  SELECT
    COUNT(Id) group_value,
    CALENDAR_YEAR(convertTimezone(CreatedDate))  year,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) month
  FROM Lead
  WHERE
    Classification__c in ('Sales Qualified Lead (SQL)')
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
    AND CreatedDate >= {start_datetime}
    AND CreatedDate <= {end_datetime}
  GROUP BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)),
    CALENDAR_MONTH(convertTimezone(CreatedDate))
  ORDER BY
    CALENDAR_YEAR(convertTimezone(CreatedDate)) DESC,
    CALENDAR_MONTH(convertTimezone(CreatedDate)) DESC,
    COUNT(Id) DESC
"""
SALESFORCE_TOTAL_MEETINGS_HELD_ON_LEADS_QUERY = """
  SELECT
    COUNT(Id) group_value,
    CALENDAR_YEAR(convertTimezone(Meeting_Set__c))  year,
    CALENDAR_MONTH(convertTimezone(Meeting_Set__c)) month
  FROM Lead
  WHERE
    Classification__c in ('Sales Qualified Lead (SQL)')
    AND Meeting_Held__c = TRUE
    AND Status != ''
    AND LeadSource in (
    'Apollo',
    'ArenaCX',
    'Brevo',
    'Clutch',
    'Customer Event',
    'Employee Referral',
    'External Referral',
    'Gated Content',
    'Google Paid',
    'Inbound - Call',
    'Outbound - Call',
    'Inbound - Email',
    'Outbound - Email',
    'Organic Search',
    'Outsource Accelerator',
    'Partner',
    'Regie.ai',
    'Salesloft',
    'Sales Team Outreach',
    'Seamless.AI',
    'Sendgrid',
    'Trade Show',
    'Trade Show CCW',
    'Zoominfo'
    )
    AND Meeting_Set__c >= {start_datetime}
    AND Meeting_Set__c <= {end_datetime}
  GROUP BY
    CALENDAR_YEAR(convertTimezone(Meeting_Set__c)),
    CALENDAR_MONTH(convertTimezone(Meeting_Set__c))
  ORDER BY
    CALENDAR_YEAR(convertTimezone(Meeting_Set__c)) DESC,
    CALENDAR_MONTH(convertTimezone(Meeting_Set__c)) DESC,
    COUNT(Id) DESC
"""
SALESFORCE_TOTAL_MONTHLY_COST_PROPOSALS_SENT_QUERY = """
  SELECT
    CALENDAR_YEAR(Date_Requested__c)  year,
    CALENDAR_MONTH(Date_Requested__c) month,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    Cost_Proposal_Sent__c = TRUE
    AND Existing_Customer__c = FALSE
    AND Date_Requested__c != null
    AND Date_Requested__c >= {start_date}
    AND Date_Requested__c <= {end_date}
  GROUP BY
    CALENDAR_YEAR(Date_Requested__c),
    CALENDAR_MONTH(Date_Requested__c)
  ORDER BY
    CALENDAR_YEAR(Date_Requested__c) DESC,
    CALENDAR_MONTH(Date_Requested__c) DESC,
    COUNT(Id) DESC
"""
SALESFORCE_TOTAL_MONTHLY_CONVERTED_LEAD_QUERY = """
  SELECT
    CALENDAR_YEAR(ConvertedDate)  year,
    CALENDAR_MONTH(ConvertedDate) month,
    COUNT(Id) group_value
  FROM Lead
  WHERE
    IsConverted = TRUE
    AND Date_Requested__c >= {start_date}
    AND Date_Requested__c <= {end_date}
  GROUP BY
    CALENDAR_YEAR(ConvertedDate),
    CALENDAR_MONTH(ConvertedDate)
  ORDER BY
    CALENDAR_YEAR(ConvertedDate) DESC,
    CALENDAR_MONTH(ConvertedDate) DESC,
    COUNT(Id) DESC
"""
SALESFORCE_TOTAL_NEW_ACCOUNTS_WON_QUERY = """
  SELECT
    CALENDAR_YEAR(New_Client_Email_Sent__c)  year,
    CALENDAR_MONTH(New_Client_Email_Sent__c) month,
    COUNT(Id) group_value
  FROM Opportunity
  WHERE
    New_Client_Email_Sent__c >= {start_date}
    AND New_Client_Email_Sent__c <= {end_date}
  GROUP BY
    CALENDAR_YEAR(New_Client_Email_Sent__c),
    CALENDAR_MONTH(New_Client_Email_Sent__c)
  ORDER BY
    CALENDAR_YEAR(New_Client_Email_Sent__c) DESC,
    CALENDAR_MONTH(New_Client_Email_Sent__c) DESC,
    COUNT(Id) DESC
"""
SALESFORCE_TOTAL_CLOSED_WON_DEALS_QUERY = """
  SELECT
    CALENDAR_YEAR(Payment_Date__c)  year,
    CALENDAR_MONTH(Payment_Date__c) month,
    COUNT_DISTINCT(Opportunity__r.Id) group_value
  FROM Payments__c
  WHERE
    Name LIKE '%(Initial Payment)%'
    AND Opportunity__r.CloseDate >= {start_date}
    AND Opportunity__r.CloseDate <= {end_date}
  GROUP BY
    CALENDAR_YEAR(Payment_Date__c),
    CALENDAR_MONTH(Payment_Date__c)
  ORDER BY
    CALENDAR_YEAR(Payment_Date__c) DESC,
    CALENDAR_MONTH(Payment_Date__c) DESC,
    COUNT_DISTINCT(Opportunity__r.Id) DESC
"""
SALESFORCE_TOTAL_CLOSED_WON_FTES_QUERY = """
  SELECT
    CALENDAR_YEAR(CloseDate)  year,
    CALENDAR_MONTH(CloseDate) month,
    SUM(Current_Number_of_Seats__c) group_value
  FROM Opportunity
  WHERE
    StageName = 'Closed Won'
    AND CloseDate >= {start_date}
    AND CloseDate <= {end_date}
  GROUP BY
    CALENDAR_YEAR(CloseDate),
    CALENDAR_MONTH(CloseDate)
  ORDER BY
    CALENDAR_YEAR(CloseDate) DESC,
    CALENDAR_MONTH(CloseDate) DESC,
    SUM(Current_Number_of_Seats__c) DESC
"""
SALESFORCE_TOTAL_CLOSED_WON_OPPORTUNITIES_QUERY = """
  SELECT
    COUNT(Id) value
  FROM Opportunity
  WHERE
    StageName = 'Closed Won'
    AND CloseDate >= {start_date}
    AND CloseDate <= {end_date}
"""
SALESFORCE_TOTAL_KICK_OFF_OPPORTUNITIES_QUERY = """
  SELECT
    COUNT(Id) value
  FROM Opportunity
  WHERE
    Kick_Off__c = TRUE
    AND CloseDate >= {start_date}
    AND CloseDate <= {end_date}
"""
# complex reports
SALESFORCE_NEW_LEADS_VS_CLOSED_WON_CONVERSION_RATE_QUERY = CompositeSOQLDto(
    queries=[
        CompositeSOQLDto(
            queries=[
                SALESFORCE_TOTAL_CLOSED_WON_OPPORTUNITIES_QUERY,
                SALESFORCE_TOTAL_COUNT_OF_LEADS_QUERY,
            ],
            function=functions.divide_numeric_reports,
        )
    ],
    function=lambda arg: arg | {"value": arg["value"] * 100},
)
SALESFORCE_CLOSED_WON_VS_SALES_QUALIFIED_CONVERSION_RATE_QUERY = CompositeSOQLDto(
    queries=[
        CompositeSOQLDto(
            queries=[
                SALESFORCE_TOTAL_CLOSED_WON_OPPORTUNITIES_QUERY,
                SALESFORCE_TOTAL_COUNT_OF_SALES_QUALIFIED_LEADS_QUERY,
            ],
            function=functions.divide_numeric_reports,
        )
    ],
    function=lambda arg: arg | {"value": arg["value"] * 100},
)
SALESFORCE_PIPELINE_PROGRESS_TRACKING_OUR_SALES_STAGES_QUERY = CompositeSOQLDto(
    queries=[
        SALESFORCE_TOTAL_COUNT_OF_LEADS_QUERY,
        SALESFORCE_TOTAL_COUNT_OF_SALES_QUALIFIED_LEADS_QUERY,
        SALESFORCE_TOTAL_NUMBER_OF_COST_PROPOSAL_QUERY,
        SALESFORCE_TOTAL_KICK_OFF_OPPORTUNITIES_QUERY,
        SALESFORCE_TOTAL_CLOSED_WON_OPPORTUNITIES_QUERY,
    ],
    function=lambda *args: functions.assign_group_names_for_numeric_reports(
        *args,
        group_names=[
            "Identified",
            "Validated",
            "Cost Proposal",
            "Kick-Off",
            "Closed Won",
        ]
    ),
)
SALESFORCE_DEAL_FALLOUT_REPORT_BY_STAGES_QUERY = CompositeSOQLDto(
    queries=[
        CompositeSOQLDto(
            queries=[
                """
                SELECT
                  NewValue,
                  OldValue
                FROM OpportunityFieldHistory
                WHERE
                  Field = 'StageName'
                ORDER BY
                  CreatedDate DESC
                """
            ],
            function=lambda records_list: [
                x for x in records_list if x["NewValue"] == "Closed Lost"
            ],
        )
    ],
    function=lambda records_list: functions.group_by(records_list, field="OldValue"),
)
