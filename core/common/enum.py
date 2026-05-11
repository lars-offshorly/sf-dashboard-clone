from enum import Enum
from typing import Type

from core.exceptions import ValidationError


class BaseEnum(Enum):
    @classmethod
    def _apply_filters(
        cls,
        include: list | tuple | set | None = None,
        exclude: list | tuple | set | None = None,
    ):
        if include is not None and exclude is not None:
            raise ValueError(
                "Both 'include' and 'exclude' cannot be provided at the same time."
            )
        include = set(include) if include else None
        exclude = set(exclude) if exclude else None
        values = {c for c in cls}
        if include:
            values = {v for v in values if {v, v.name, v.value} & include}
        if exclude:
            values = {v for v in values if not ({v, v.name, v.value} & exclude)}
        return values

    @classmethod
    def names(
        cls,
        include: list | tuple | set | None = None,
        exclude: list | tuple | set | None = None,
    ):
        return [v.name for v in cls._apply_filters(include, exclude)]

    @classmethod
    def values(
        cls,
        include: list | tuple | set | None = None,
        exclude: list | tuple | set | None = None,
    ):
        return [v.value for v in cls._apply_filters(include, exclude)]

    @classmethod
    def items(
        cls,
        include: list | tuple | set | None = None,
        exclude: list | tuple | set | None = None,
    ):
        return [v for v in cls._apply_filters(include, exclude)]


class ProviderEnum(BaseEnum):
    HR_HUB = "hr_hub"
    WEAVES = "weaves"
    ORCHESTRATION = "orchestration"
    DATA_FORMULATION = "data_formulation"


class DashboardUserRoles(BaseEnum):
    MEMBER = "member"
    VIEWER = "viewer"
    GUEST = "guest"


class Modules(BaseEnum):
    hr_hub = "HR Hub"
    projects = "Projects"
    tickets = "Tickets"
    weaves = "Weaves"
    kpi = "KPI"
    salesforce = "Salesforce"
    knit_ai = "Knit AI"


class FilterFieldTypes(BaseEnum):
    STATIC = "static"
    DYNAMIC = "dynamic"
    DATE_RANGE = "date_range"


class WidgetFormulaTypes(BaseEnum):
    OPERATOR = "operator"
    DATASET = "dataset"
    NUMBER = "number"


class SharedWidgetStatuses(BaseEnum):
    PENDING = "pending"
    FAILED = "failed"
    ACCEPTED = "accepted"
    DECLINED = "declined"


class DashboardModules(BaseEnum):
    hr_hub = "HR Hub"
    projects = "Projects"
    tickets = "Tickets"
    weaves = "Weaves"
    dashboards = "Dashboards"
    knit_ai = "Knit AI"


class RelationTypes(BaseEnum):
    queue = "Queue"
    weave = "Weave"
    project = "Project"
    module = "Module"


class DashboardTemplateUID(BaseEnum):
    HR_HUB_PERSONAL = "HR Hub Personal"
    HR_HUB_ATTENDANCE = "HR Hub Attendance"
    HR_HUB_ATTENDANCE_PERSONAL = "HR Hub Attendance Personal"
    HR_HUB_HR_ADMIN = "HR Hub HR Admin"
    HR_HUB_LEAVES = "HR Hub Leaves"
    HR_HUB_LEAVES_PERSONAL = "HR Hub Leaves Personal"
    HR_HUB_PAYROLL = "HR Hub Payroll"
    PROJECTS_MODULE = "Projects Module"
    PROJECTS_PROJECT = "Projects Project"
    TICKETS_MODULE = "Tickets Module"
    TICKETS_QUEUE = "Tickets Queue"
    WEAVES_WEAVE = "Weaves Weave"
    KNIT_TICKETS_DASHBOARD = "KNIT Tickets Dashboard"
    SALESFORCE_DASHBOARD_V2 = "Salesforce Dashboard V2"
    HOME = "Home"


class WidgetTemplateUID(BaseEnum):
    HR_HUB_HEADCOUNT = "Headcount"
    HR_HUB_EMPLOYEE_GROWTH_RATE = "Employee Growth Rate"
    HR_HUB_EMPLOYEE_ACCESSION_RATE = "Employee Accession Rate"
    HR_HUB_NEW_HIRES = "New Hires"
    HR_HUB_ATTRITION_RATE = "Attrition Rate"
    HR_HUB_RESIGNATION_COUNT = "Resignation Count"
    HR_HUB_90_DAY_QUIT_RATE = "90 Day Quit Rate"
    HR_HUB_ABSENTEEISM_RATE = "Absenteeism Rate"
    HR_HUB_EMPLOYEE_PER_EMPLOYMENT_GROUP = "Employee Per Employment Group"
    HR_HUB_SALARY_AVERAGE = "Salary Average"
    HR_HUB_GENDER_PER_EMPLOYMENT = "Gender Per Employment"
    HR_HUB_EMPLOYMENT_STATUS = "Employment Status"
    HR_HUB_AGE_BRACKET = "Age Bracket"
    HR_HUB_SALARY_CHANGE = "Salary Change"
    HR_HUB_NEW_HIRES_PER_DEPARTMENT = "New Hires Per Department"
    HR_HUB_TOTAL_ABSENCES = "Total Absences"
    HR_HUB_TOTAL_LATES = "Total Lates"
    HR_HUB_TOTAL_OVERBREAKS = "Total Overbreaks"
    HR_HUB_TOTAL_UNDERTIME = "Total Undertime"
    HR_HUB_ABSENCES_CURRENT_MONTH = "Absences Current Month"
    HR_HUB_UNDERTIME_CURRENT_MONTH = "Undertime Current Month"
    HR_HUB_LATE_CURRENT_MONTH = "Late Current Month"
    HR_HUB_OVERBREAK_CURRENT_MONTH = "Overbreak Current Month"
    HR_HUB_LEAVES_TAKEN = "Leaves Taken"
    HR_HUB_LEAVE_CREDITS = "Leave Credits"
    PROJECTS_PENDING_PROJECT = "Pending Project"
    PROJECTS_PENDING_TASKS = "Pending Tasks"
    PROJECTS_RESOLVED_TASKS = "Resolved Tasks"
    PROJECTS_CLOSED_TASKS = "Closed Tasks"
    PROJECTS_TASKS_PER_STATUS = "Tasks Per Status"
    PROJECTS_PROJECT_PER_STATUS = "Project Per Status"
    PROJECTS_TASKS_PER_PRIORITY = "Tasks Per Priority"
    PROJECTS_PROJECT_PER_PRIORITY = "Project Per Priority"
    TICKETS_NEW_TICKETS = "New Tickets"
    TICKETS_CLOSED_TICKETS = "Closed Tickets"
    TICKETS_REOPEN_TICKETS = "Reopen Tickets"
    TICKETS_TICKETS_ON_HOLD = "Tickets On Hold"
    TICKETS_TICKETS_PER_QUEUE = "Tickets Per Queue"
    TICKETS_TICKETS_PER_TYPE = "Tickets Per Type"
    TICKETS_TICKETS_PER_STATUS_PER_MONTH = "Tickets Per Status Per Month"
    TICKETS_TICKETS_PER_ASSIGNEE = "Tickets Per Assignee"
    TICKETS_TICKETS_PER_PRIORITY = "Tickets Per Priority"
    TICKETS_TICKETS_PER_IMPACT = "Tickets Per Impact"

    # sales dashboard
    # by lead source
    SALESFORCE_MONTHLY_LEADS_PER_SOURCE = "Monthly Leads per Source"
    SALESFORCE_MONTHLY_SALES_QUALIFIED_LEADS_PER_SOURCE = (
        "Monthly Sales Qualified Leads per Source"
    )
    SALESFORCE_MEETINGS_HELD_ON_LEADS_PER_SOURCE = "Meetings Held on Leads per Source"
    SALESFORCE_MONTHLY_COST_PROPOSALS_SENT_PER_SOURCE = (
        "Monthly Cost Proposals Sent per Source"
    )
    SALESFORCE_MONTHLY_CONVERTED_LEAD_PER_SOURCE = "Monthly Converted Lead per Source"
    SALESFORCE_NEW_ACCOUNTS_WON_PER_SOURCE = "New Accounts Won per Source"
    SALESFORCE_CLOSED_WON_DEALS_PER_SOURCE = "Closed Won Deals per Source"
    SALESFORCE_CLOSED_WON_FTES_PER_SOURCE = "Closed Won FTEs per Source"
    # by report
    SALESFORCE_DEAL_FALLOUT_REPORT_BY_LOSS_REASON = "Deal Fallout Report by Loss Reason"
    SALESFORCE_DEAL_FALLOUT_REPORT_BY_STAGES = "Deal Fallout Report by Stages"
    # by sales rep
    SALESFORCE_MONTHLY_LEADS_PER_REP = "Monthly Leads per Rep"
    SALESFORCE_MONTHLY_SALES_QUALIFIED_LEADS_PER_REP = (
        "Monthly Sales Qualified Leads per Rep"
    )
    SALESFORCE_MEETINGS_HELD_ON_LEADS_PER_REP = "Meetings Held on Leads per Rep"
    SALESFORCE_MONTHLY_COST_PROPOSALS_SENT_PER_REP = (
        "Monthly Cost Proposals Sent per Rep"
    )
    SALESFORCE_MONTHLY_CONVERTED_LEAD_BY_REP = "Monthly Converted Lead by Rep"
    SALESFORCE_NEW_ACCOUNTS_WON_PER_REP = "New Accounts Won per Rep"
    SALESFORCE_CLOSED_WON_DEALS_PER_REP = "Closed Won Deals per Rep"
    SALESFORCE_CLOSED_WON_FTES_PER_REP = "Closed Won FTEs per Rep"
    # total counts
    SALESFORCE_TOTAL_COUNT_OF_LEADS = "Total Count of Leads"
    SALESFORCE_TOTAL_COUNT_OF_SALES_QUALIFIED_LEADS = (
        "Total Count of Sales Qualified Leads"
    )
    SALESFORCE_TOTAL_NUMBER_OF_MEETINGS_HELD = "Total Number of Meetings Held"
    SALESFORCE_TOTAL_NUMBER_OF_COST_PROPOSAL = "Total Number of Cost Proposal"
    SALESFORCE_PIPELINE_PROGRESS_TRACKING_OUR_SALES_STAGES = "Pipeline Progress: Tracking Our Sales Stages"  # not a count but in counts block
    SALESFORCE_TOTAL_INITIAL_AMOUNT_OF_CLOSED_WON = "Total Initial Amount of Closed Won"
    SALESFORCE_NEW_LEADS_VS_CLOSED_WON_CONVERSION_RATE = (
        "New Leads vs Closed Won Conversion Rate"
    )
    SALESFORCE_CLOSED_WON_VS_SALES_QUALIFIED_CONVERSION_RATE = (
        "Closed Won Vs Sales Qualified Conversion Rate"
    )
    SALESFORCE_TOTAL_CLOSED_WON_OPPORTUNITIES = (
        "Total Number of Closed Won Opportunities"
    )
    # pipeline summary
    SALESFORCE_TOTAL_MONTHLY_LEADS = "Total Monthly Leads"
    SALESFORCE_TOTAL_MONTHLY_SALES_QUALIFIED_LEADS = (
        "Total Monthly Sales Qualified Leads"
    )
    SALESFORCE_TOTAL_MEETINGS_HELD_ON_LEADS = "Total Meetings Held on Leads"
    SALESFORCE_TOTAL_MONTHLY_COST_PROPOSALS_SENT = "Total Monthly Cost Proposals Sent"
    SALESFORCE_TOTAL_MONTHLY_CONVERTED_LEAD = "Total Monthly Converted Lead"
    SALESFORCE_TOTAL_NEW_ACCOUNTS_WON = "Total New Accounts Won"
    SALESFORCE_TOTAL_CLOSED_WON_DEALS = "Total Closed Won Deals"
    SALESFORCE_TOTAL_CLOSED_WON_FTES = "Total Closed Won FTEs"


class PlacementDirections(BaseEnum):
    BELOW = "Below"
    ABOVE = "Above"


class QueueMemberRoles(BaseEnum):
    MEMBER = "Member"
    MANAGER = "Manager"


class ParameterSortTypes(BaseEnum):
    ASCENDING = "asc"
    DESCENDING = "desc"


class UserRoles(BaseEnum):
    ADMIN = "Admin"
    MANAGER = "Manager"
    EMPLOYEE = "Employee"
    HR_ADMIN = "HR Admin"
    HR_MEMBER = "HR Member"
    TIMEKEEPER = "Timekeeper"
    TIMEKEEPING_ADMIN = "Timekeeping Admin"


class Integrations(BaseEnum):
    SALESFORCE = "Salesforce"


class LeaderboardRankingRules(BaseEnum):
    HIGHEST_TO_LOWEST = "highest_to_lowest"
    LOWEST_TO_HIGHEST = "lowest_to_highest"


class WidgetTypeIds(int, Enum):
    NUMERIC = 1
    TEXT = 2
    CHART = 3
    LIST = 4
    CALENDAR = 5
    NEWS_FEED = 6
    ATTENDANCE = 7
    INSIGHT = 8
    LEADERBOARD = 9
    EMBED = 10


class BonusTriggerTypes(BaseEnum):
    RANK_EQ_N_FOR_N_DAYS = "rank_eq_n_for_n_days"
    RANK_GTE_N_FOR_N_DAYS = "rank_gte_n_for_n_days"
    N_RANKS_GAIN_FOR_N_DAYS = "n_ranks_gain_for_n_days"


class BonusTriggerOperations(BaseEnum):
    ADDITION = "addition"
    MULTIPLICATION = "multiplication"


class WeavesAggregateOperators(BaseEnum):
    COUNT = "count"
    SUM = "sum"
    AVERAGE = "average"
    MIN = "min"
    MAX = "max"

    def aggregate(self, sequence):
        mapping = {
            self.COUNT.value: len(sequence),
            self.SUM.value: sum(sequence),
            self.AVERAGE.value: (sum(sequence) / len(sequence)) if sequence else 0,
            self.MIN.value: min(sequence) if sequence else 0,
            self.MAX.value: max(sequence) if sequence else 0,
        }
        return mapping[self.value]


def validate_str_enum(value: str, enum_: Type[BaseEnum]) -> str:
    allowed_values = enum_.values()
    if value not in allowed_values:
        allowed_values_str = ", ".join(allowed_values)
        raise ValidationError(
            f"{value} is not a valid enumeration member; permitted: {allowed_values_str}"
        )
    return value
