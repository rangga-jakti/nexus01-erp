from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0002_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='user',
            name='companies',
            field=models.ManyToManyField(blank=True, related_name='users', through='accounts.UserCompany', through_fields=('user', 'company'), to='organization.company'),
        ),
    ]
