from django.shortcuts import render

# Create your views here.

import pandas as pd

from pathlib import Path
from django.shortcuts import render


def job_list(request):

    dataset = Path(__file__).resolve().parent / 'jobs.csv'

    jobs = pd.read_csv(dataset).fillna("")

    return render(
        request,
        'jobs.html',
        {'jobs': jobs.to_dict('records')}
    )
