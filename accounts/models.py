import re
from django.db import models
from django.db.models import Max

from django.db import models
from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password

class SCUsername(models.Model):
    compc     = models.CharField(max_length=18)
    usrid     = models.CharField(max_length=4, primary_key=True)  # Django pk
    descr     = models.CharField(max_length=40)
    ulevl     = models.CharField(max_length=1)
    desig     = models.CharField(max_length=40, null=True, blank=True)
    paswd     = models.CharField(max_length=100)  # ab plain save karenge
    pdate     = models.DateTimeField()
    lockl     = models.IntegerField()
    contr     = models.IntegerField(null=True, blank=True)
    stats     = models.CharField(max_length=1, null=True, blank=True)
    ftime     = models.DateTimeField(null=True, blank=True)
    ttime     = models.DateTimeField(null=True, blank=True)
    plife     = models.DecimalField(max_digits=5, decimal_places=0, null=True, blank=True)
    profile   = models.IntegerField(null=True, blank=True)
    scr       = models.CharField(max_length=1, null=True, blank=True)
    roleid    = models.IntegerField(null=True, blank=True)
    roleid2   = models.IntegerField(null=True, blank=True)
    title     = models.CharField(max_length=100, null=True, blank=True)
    mf        = models.CharField(max_length=100, null=True, blank=True)
    mobile_no = models.CharField(max_length=25, null=True, blank=True)
    dept      = models.CharField(max_length=100, null=True, blank=True)
    erp_user  = models.CharField(max_length=1, null=True, blank=True)
    flg       = models.CharField(max_length=1, null=True, blank=True)
    ter_free  = models.CharField(max_length=1, null=True, blank=True)
    bpwd      = models.CharField(max_length=100, null=True, blank=True)
    name      = models.CharField(max_length=200, null=True, blank=True)
    empno     = models.CharField(max_length=10, null=True, blank=True)
    cflg      = models.CharField(max_length=1, null=True, blank=True)
    old_new   = models.IntegerField(null=True, blank=True)

    class Meta:
        db_table = 'sc_username'
        managed = False  # table aap SQL se banayenge

    # helpers
    @staticmethod
    def next_usrid() -> str:
        """
        Usrid 4-digit numeric auto generate: max + 1, left-pad with zeros.
        """
        # filter numeric only usrid; agar mix ho to simple approach: numeric ones ka max.
        qs = SCUsername.objects.raw(
            "SELECT usrid FROM sc_username WHERE usrid ~ '^[0-9]+$' ORDER BY usrid::int DESC LIMIT 1"
        )
        max_val = 0
        for row in qs:
            try:
                max_val = int(row.usrid)
            except ValueError:
                pass
            break
        return f"{max_val + 1:04d}"

    def set_password(self, raw_password: str):
        self.paswd = make_password(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password(raw_password, self.paswd)

    @staticmethod
    def create_user(descr: str, dept: str, raw_password: str, compc: str = 'DEFAULT'):
        user = SCUsername(
            compc=compc,
            usrid=SCUsername.next_usrid(),
            descr=descr,
            paswd=raw_password,  # ab plain save karenge    
            ulevl='1',
            desig='',
            pdate=timezone.now(),
            lockl=0,
            dept=dept,
            stats='A',  # Active
        )
        user.save()
        return user



# sc model 01  new  table 



class ScModlvl01(models.Model):
    mcode = models.CharField(max_length=3, primary_key=True)
    descr = models.CharField(max_length=100)
    stats = models.CharField(max_length=1)  # 'E' or 'D'
    dfdir = models.CharField(max_length=10, null=True, blank=True)  # <-- NULL allow
    entdt = models.DateTimeField(default=timezone.now)  # <-- backend timestamp only

    class Meta:
        db_table = 'sc_modlvl01'
        managed = False
    @staticmethod
    def next_mcode():
        max_code = ScModlvl01.objects.aggregate(Max("mcode"))["mcode__max"] or "M00"
        num = int(max_code[1:]) + 1
        return f"M{num:02d}"



# sc model 02  new  table


class ScModlvl02(models.Model):
    scode = models.CharField(max_length=3, primary_key=True)          # e.g. S01
    descr = models.CharField(max_length=100)                           # name
    stats = models.CharField(max_length=1)                             # 'E' or 'D'
    ent_dt = models.DateTimeField(default=timezone.now)                # backend timestamp only
    ordby = models.PositiveSmallIntegerField(null=True, blank=True)    # optional sort (numeric(2))

    class Meta:
        db_table = 'sc_modlvl02'
        managed = False

    @staticmethod
    def next_scode() -> str:
        """
        scode auto-generate: last numeric part + 1.
        Assumes codes like S01, S02 ... (zero-padded).
        """
        max_code = ScModlvl02.objects.aggregate(Max("scode"))["scode__max"] or "S00"
        m = re.search(r'(\D*)(\d+)$', max_code)  # prefix + digits
        if m:
            prefix = m.group(1) or "S"
            num = int(m.group(2)) + 1
            width = len(m.group(2))
            return f"{prefix}{num:0{width}d}"
        return "S01"
    

    # scmodel 3 new  table


class ScModlvl03(models.Model):
    tcode = models.CharField(max_length=4, primary_key=True)  # e.g. T001
    descr = models.CharField(max_length=100)
    mcode = models.CharField(max_length=3)
    scode = models.CharField(max_length=3)
    stats = models.CharField(max_length=1, default="E")

    class Meta:
        db_table = 'sc_modlvl03'
        managed = False

    @staticmethod
    def next_tcode() -> str:
        from django.db.models import Max
        import re
        last = ScModlvl03.objects.aggregate(Max("tcode"))["tcode__max"] or "T000"
        m = re.search(r'(\D*)(\d+)$', last)
        if m:
            prefix, num, width = (m.group(1) or "T"), int(m.group(2)) + 1, len(m.group(2))
            return f"{prefix}{num:0{width}d}"