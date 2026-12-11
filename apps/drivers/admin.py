from django.contrib import admin
from apps.fleet.admin import HistoryAdmin
from .models import DriverProfile, DriverLicence, DriverAuthorisation, CustodyException

admin.site.register([DriverProfile, DriverLicence, DriverAuthorisation, CustodyException], HistoryAdmin)
