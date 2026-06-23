def jobName = "Full Job Jenkins Path"
def job = Jenkins.instance.getItemByFullName(jobName)

job.getBuilds().each { it.delete() }
job.nextBuildNumber = 1
job.save()
