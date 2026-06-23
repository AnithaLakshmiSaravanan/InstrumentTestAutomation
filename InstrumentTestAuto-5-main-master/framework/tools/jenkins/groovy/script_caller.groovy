import jenkins.model.*
import jenkins.model.Jenkins
import hudson.model.ParametersAction
import hudson.model.StringParameterValue


'''
    +++++++++++++++++++++++++++++++++++++++++++++++++++++++
    ++++++++++++++++   Global Definitions  ++++++++++++++++
    +++++++++++++++++++++++++++++++++++++++++++++++++++++++
'''
SLEEP_5_SECONDS = 5000

env = build.getEnvironment(listener)
entry_job = env.JOB_ENTRY_POINT

top_cause = ""
my_cause = []

'''
    ++++++++++++++++++++++++++++++++++++++++++++++++++++
    ++++++++++++++++   Utility Scripts  ++++++++++++++++
    ++++++++++++++++++++++++++++++++++++++++++++++++++++
'''
def extract_subjobs(list_of_NodeList) {
    def builderFilter = {  builder -> builder.name().contains("parameterizedtrigger") }
    def triggerFilter = {  trigger -> ["projects", "condition"].contains(trigger.name()) }
    def subJobMap = [:]
    
    list_of_NodeList.each { node_list ->
        // for all nodes
        node_list.each { node ->
            /// get all the "parameterizedtrigger" builders
            node.children().findAll( builderFilter ).each { builder ->
                // for all the entries in the builder
                builder.children().each { child ->
                    /// get all the triggers
                    child.value().findAll( builderFilter ).each { parameterized_trigger ->
                        def projects = ""
                        def condition = ""
                        // for each trigger
                        parameterized_trigger.findAll( triggerFilter ).each { trigger ->
                            // extract the project name and the condition
                            if (trigger.name() == "projects") {
                                projects = trigger.value().toString().replace("[", "").replace("]", "")
                            } else if (trigger.name() == "condition") {
                                condition = trigger.value().toString().replace("[", "").replace("]", "")
                            }
                        }
                        
                        if ( projects.contains( "," )) {
                            projects.split( "," ).each { job -> subJobMap."${job}" = "${condition}" }
                        } else {
                            subJobMap."${projects}" = "${condition}"
                        }
                    }
                }
            }
        }
    }
    
    return subJobMap
}


def job_path_absolute(parent_path, new_job_path) {
    def pathList = []
    if ( parent_path.size() > 0 ) {
        if ( parent_path.contains( "/" )) {
            spL = parent_path.split("/")
            spL.each { tkn -> pathList.add( tkn ) }
        } else {
            pathList.add( parent_path )
        }
    }
    
    if (new_job_path.startsWith("/")) { pathList = [] }
    
    njList = new_job_path.split("/")
    
    njList.each { pathToken ->
        if ( pathToken.size() == 0 ) {
            // do nothing
        } else if ( pathToken == "." ) {
            // do nothing
        } else if ( pathToken == ".." ) {
            if ( pathList.size() > 0 ) { pathList.removeAt( pathList.size() - 1 ) }
        } else {
            pathList.add( pathToken )
        }
    }
    
    return pathList.join("/")
}


def path_split(jobname) {
    def jobPath = ""
    def simpleJobName = jobname
    
    if (jobname.contains("/")) {
        jobPath = jobname.split("/")[0..-2].join("/")
        simpleJobName = jobname.split("/")[-1]
    }
    
    return [ jobPath, simpleJobName ]
}



def processJob(jobname) {
    def subJobList = []
    
    (jobPath, simpleJobName) = path_split(jobname)
    
    atJob = jenkins.model.Jenkins.instance.getItemByFullName(jobname)
    
    if (atJob) {
        cfn =  atJob.getConfigFile()
        
        cfx = cfn.asString().replaceAll("\r","")
        cxml = new XmlParser().parseText(cfx)
        
        assert cxml instanceof groovy.util.Node
        assert cxml.builders instanceof groovy.util.NodeList
        assert cxml.publishers instanceof groovy.util.NodeList
        
        nLst = [cxml.builders, cxml.publishers]
        
        sjM = extract_subjobs(nLst)
        
        if (sjM.size() > 0) {
            sjM.each { k, v ->
                if ( k.contains(",") ) {
                    jbL = k.split(",")
                    
                    jbL.each { sj ->
                        subJobList.add( job_path_absolute( jobPath, sj ) )
                    }
                } else {
                    subJobList.add( job_path_absolute( jobPath, k ) )
                }
            }
        }
    }
    
    return subJobList
}


def get_job_key(job_map, job){
    (_not_used_, simpleJobName) = path_split(job)
    simple_key = simpleJobName.toLowerCase()
    key = simple_key
    i = 1
    
    while (job_map.containsKey(key)) {
        i++
        key = simple_key + "_" + i.toString()
    }
    
    return key
}


def map_the_pipe(entry_node) {
    completed_job_list = []
    job_map = [ : ]
    job_key_map = [ : ]
    
    jk = get_job_key(job_map, entry_node)
    job_map[ jk ] = [ job_name:entry_node, sub_jobs:[] ]
    job_key_map[ entry_node ] = jk
    
    to_do_list = [entry_node]
    
    while ( to_do_list.size() > 0 ) {
        // always do the job at the head of the list
        this_job = to_do_list[0]
        this_job_key = job_key_map[ this_job ]
        
        // and remove it from the list
        to_do_list.removeAt( 0 )
        sjList = processJob( this_job )
        sjMapList = []
        // add the job just process to the completed list
        completed_job_list.add( this_job )
        
        // add the subJobs just received to the list of jobs to process
        sjList.each { sJob ->
            if ((! completed_job_list.contains( sJob )) &&
                ( ! to_do_list.contains( sJob )) &&
                ( sJob != env.JOB_NAME )) {
                to_do_list.add( sJob )
                
                sjKey = get_job_key(job_map, sJob)
                job_map[ sjKey ] = [ job_name:sJob, sub_jobs:[] ]
                
                job_key_map[ sJob ] = sjKey
                
                jm = job_map[ this_job_key ]
                jm[ 'sub_jobs' ].add( sjKey )
            }
        }
    }
    
    return [ completed_job_list, job_map ]
}


def get_job_list(entry_node) {
    (job_list, job_map) = map_the_pipe( entry_node )
    return job_list
}


def get_job_map(entry_node) {
    return map_the_pipe( entry_node )[ 1 ]
}


def get_last_build_url(simpleJobName, atJob) {
    def urlList = []
    lBld = atJob.getLastBuild()
    
    if (lBld) {
        if (simpleJobName.startsWith("FLASH_")) {
            // skip it
        }
        else {
            urlList.add(lBld.getAbsoluteUrl())
        }
    }
    
    return urlList
}

def getUpstreamCauses(cause,causeList) {
    if (cause.getShortDescription().contains("upstream project")) {
        uSCs = cause.getUpstreamCauses()
        for (uSC in uSCs) {
            causeList.add(uSC.getShortDescription())
            getUpstreamCauses(uSC, causeList)
        }
    }
}

def get_build_causes(lBld, getUpStream = true) {
    def causeList = []
	
	jbCL = lBld.getCauses()
	for (jbC in jbCL) {
		causeDesc = jbC.getShortDescription()
		causeList.add(causeDesc)
		if (getUpStream) { getUpstreamCauses(jbC, causeList) }
	}
	
	return causeList
}

def get_last_build_causes(atJob, getUpStream = true) {
    def causeList = []
    def lBld = atJob.getLastBuild()
    
    if (lBld) {
		causeList = get_build_causes(lBld, getUpStream)
    }
    
    return causeList
}


def pipe_is_active(entry_node) {
    def job_list = get_job_list(entry_node)
    
    for (jb in job_list) {
        atJob = jenkins.model.Jenkins.instance.getItemByFullName(jb)
        
        if ( atJob && ( atJob.isInQueue() || atJob.isBuilding() )) { return true }
    }
    
    return false
}


def delete_builds_and_reset_number_number(entry_node){
    job = jenkins.model.Jenkins.instance.getItemByFullName(entry_node)
    
    if (job) {
        job.getBuilds().each { it.delete() }
        job.nextBuildNumber = 1
        job.save()
    }
}

def extract_jobname_and_build_number( cause_string ) {
    // We search for a number with a "," because this is what is passed to us
	def matcher = cause_string =~/"(.+)".*build number ([0-9,]+)$/
	def trigJob = matcher[0][1]

    def build_num_s = matcher[0][2]
    build_num_s = build_num_s.replace(',', '')

	def buildNum = build_num_s.toInteger()
	
	return [ trigJob, buildNum ]
}


def job_is_from_the_same_root(causeList) {
    def retVal = false
    
    if (top_cause.size() == 0) {
        // if we don't have a top_cause assume root is the same
    	retVal = true
    } else if (causeList.contains(top_cause)) {
        retVal = true
    }
    
    return retVal
}


def job_result_is_success(atJob) {
    return (atJob.getLastBuild().getResult() == hudson.model.Result.SUCCESS)
}



class job_pipeline {
    def Disabled = 0
    def NotStarted = 1
    def InProgress = 2
    def Success = 3
    def Fail = 4
    def EndCheck = 99

    private boolean  report_state = true
    private boolean  ignore_failures = false
    private def job = null
    private def build = null
    private def jkns_q = null
    private boolean  has_subjobs
    private def subjobs = []
    private def top_cause = ""
    private def earliest_start_time = 0
    private def handled_queued_items = []
    
    String job_name = ""
    def listener = null
    
    /* Default Constructor */
    job_pipeline ( name, entry_job, entry_build, top_cause, earliest_start_time, listener, ignore_failures=false ) {
        this.has_subjobs = false
        this.job_name = name
        this.job = jenkins.model.Jenkins.instance.getItemByFullName(job_name)
        this.listener = listener
        this.ignore_failures = ignore_failures
        this.top_cause = top_cause
        this.earliest_start_time = earliest_start_time
        this.jkns_q = jenkins.model.Jenkins.instance.queue
        
        
        if (name == entry_job) {
            if (entry_build) {
                this.build = entry_build
                report ("Using build: ${this.job_name} ${this.build.getDisplayName()}" )
            }
        }
    }
    
    /* link the supplied job as a downstream job of this one */
    void add_sub_job ( subjob ) {
        this.has_subjobs = true
        this.subjobs << subjob
    }
    
    void report( message, once=false ) {
        if ( once &&  this.report_state ) {
            this.listener.getLogger().println ( message )
            this.report_state = false
        } else if ( !once ) {
            this.listener.getLogger().println ( message )
        }
    }
    
    /* Report whether the job is Queued or not */
    boolean isQueued() {
        if ( this.build == null ) {
            if ( this.job.isInQueue() ) {
                def qItems = this.jkns_q.items
                for ( qItem in qItems ) {
                    try {
                        if ( qItem.task.getFullName() == this.job_name ) {
                            def qId = qItem.getId()
                            
                            if ( this.handled_queued_items.contains(qId) ) { return false }
                            
                            if ( get_build_causes(qItem).contains(this.top_cause) ) { return true }
                            
                            this.handled_queued_items << qId
                        }
                    } catch(groovy.lang.MissingMethodException e) {
                        // Pipeline sub-jobs do not have getFullName()
                        // They are instances of
                        //   org.jenkinsci.plugins.workflow.support.steps.ExecutorStepExecution$PlaceholderTask
                        // Since we are not interested in them, skip.
                        //
                        // Alternatively, we could check that the item we are looking at is of type
                        //   hudson.model.FreeStyleProject
                    }
                }
            }
        }
        
        return false
    }
    
    /* Report whether the job is Disabled or Not */
    boolean isDisabled() {
        if ( this.build == null ) {
            return ( ! this.job.isBuildable() )
        }
        
        return false
    }
    
    
    def path_split() {
        def jobPath = ""
        def simpleJobName = this.job_name
        
        if (this.job_name.contains("/")) {
            jobPath = this.job_name.split("/")[0..-2].join("/")
            simpleJobName = this.job_name.split("/")[-1]
        }
        
        return [ jobPath, simpleJobName ]
    }
    
    
    def getUpstreamCauses(cause,causeList) {
        if (cause.getShortDescription().contains("upstream project")) {
            def uSCs = cause.getUpstreamCauses()
            for (uSC in uSCs) {
                causeList << uSC.getShortDescription()
                getUpstreamCauses(uSC, causeList)
            }
        }
    }
    
    
    def get_build_causes(lBld, getUpStream = true) {
        def causeList = []
        
        def jbCL = lBld.getCauses()
        for (jbC in jbCL) {
            def causeDesc = jbC.getShortDescription()
            causeList.add(causeDesc)
            if (getUpStream) { getUpstreamCauses(jbC, causeList) }
        }
        
        return causeList
    }
    
    
    /* Report whether the job is active or Not */
    boolean isBuilding() {
        if ( this.build == null ) {
            /* try and find the correct build */
            def builds = this.job.getBuilds().byTimestamp(this.earliest_start_time, new Date().getTime())
            
            if ( builds.size() > 0 ) {
                /* there may be more than one qualifying build */
                def bLst = []
                builds.each { bld ->
                    def cause_list = get_build_causes(bld)
                    if ( cause_list.contains(this.top_cause) ) {bLst << bld}
                }
                
                /* most recent first */
                if ( bLst.size() > 0 ) {
                    this.build = bLst[ 0 ]
                    report ("Using build: ${this.job_name} ${this.build.getDisplayName()}" )
                }
            }
        }
        
        if ( this.build == null ) {
            return false
        }
        
        return this.build.isBuilding()
    }
    
    
    boolean wasSkipped() {
        if ( this.build == null ) {
            return true
        }
        
        return false
    }
    
    
    int myStatus() {
        if ( this.build.getResult().toString() == "SUCCESS" ) {
            return this.Success
        }
        
        return this.Fail
    }
    
    
    def clear_the_known_builds() {
        if (!this.top_cause.contains(this.job_name)){
            this.build = null
        }
        
        if ( this.has_subjobs ) {
            for ( sub_job in this.subjobs) {
                sub_job.clear_the_known_builds()
            }
        }
    }
    
    
    /* Get the current status, of this and any downstream jobs.
     * Ignore downstream if the test is Disabled, still in Progress, or Failed
     * 
     * Possible Return values :
     *   - Disabled, InProgress, Success, Fail
     */
    int get_jenkins_status (may_be_queued = true) {
        if ( may_be_queued ) {
            if ( this.isQueued() ) {
                return this.InProgress
            }
        }
        
        if ( this.isDisabled() ) {
            report ( "${this.job_name} is Disabled", true )
            return this.Disabled
        }
        
        if ( this.isBuilding() )  {
            report ( "${this.job_name} is In Progress", true )
            return this.InProgress
        }
        
        if ( this.wasSkipped() ) {
            return this.NotStarted
        }
        
        def my_status = this.myStatus()
        if ( this.ignore_failures ) { my_status = this.Success }
        
        if ( my_status == this.Success ) {
            if ( this.has_subjobs ) {
                for ( sub_job in this.subjobs) {
                    def sub_job_status = sub_job.get_jenkins_status()
                    if ( sub_job_status == this.InProgress ) {
                        my_status =  this.InProgress 
                    } else if ( ( sub_job_status == this.Fail ) &&
                                ( my_status != this.InProgress ) ) {
                        my_status = this.Fail
                    }
                }
            }
            return my_status
        }
        
        report ( "${this.job_name} isn't SUCCESS - Fail", true )
        return this.Fail
    }
    
    
    def get_build_urls( pipeline_url_list,  fails_only=false ) {
        if ( this.build != null ) {
            def my_status = this.myStatus()
            
            if (( fails_only && ( my_status == this.Fail ) ) || ( ! fails_only )) {
                def jb_url = this.build.getAbsoluteUrl()
                def simpleJobName = this.path_split()[ 1 ]
                
                pipeline_url_list << jb_url
                this.listener.getLogger().println ( "**** Job url for ${simpleJobName} is : \n${jb_url}" )
                
            }
            
            if ((( my_status == this.Success ) || ( this.ignore_failures )) && ( this.has_subjobs )) {
                for ( sub_job in this.subjobs ) {
                    pipeline_url_list = sub_job.get_build_urls( pipeline_url_list, fails_only )
                }
            }
        }
        
        return pipeline_url_list
    }
    
    
    def get_build_logs( script, fails_only=false ) {
        if ( this.build != null ) {
            def my_status = this.myStatus()
            
            if (( fails_only && ( my_status == this.Fail ) ) || ( ! fails_only )) {
                def jobId = this.build.getId()
                def causeList = this.get_build_causes(this.build, true)
                this.listener.getLogger().println "   - ${this.job_name} #${jobId}  : caused by"
                causeList.each{ this.listener.getLogger().println "        - ${it}" }
                
                def outFileName = script.build.workspace.toString() + File.separator +  "logs" + File.separator + this.job_name.replaceAll("/","-")+ "-${jobId}" + ".log"
                def channel = script.build.workspace.channel
                def outFile = new hudson.FilePath(channel, outFileName)
                def outStream = outFile.write()
                this.build.writeWholeLogTo( outStream )
                outStream.close()
            }
            
            if ((( my_status == this.Success ) || ( this.ignore_failures )) && ( this.has_subjobs )) {
                for ( sub_job in this.subjobs ) {
                    sub_job.get_build_logs( script, fails_only )
                }
            }
        }
    }
}

def build_job_pipeline(entry_node, may_be_queued=false) {
    def job_map = get_job_map( entry_node )
    def jobs = [:]
    def entryBuild = null
    def earliest_start_time = 0
    
    /* Find the Root Build, and the start time */
    entryJob = jenkins.model.Jenkins.instance.getItemByFullName(entry_node)
    
    if ( my_cause.size() > 0 ) {
        if (entry_node == my_cause[ 0 ] ) {
            entryBuild = entryJob.getBuildByNumber(my_cause[ 1 ])
        }
    }
    
    if (( entryBuild == null ) && (!may_be_queued)) {
        entryBuild = entryJob.getLastBuild()
    }
    
    if (entryBuild) {
        earliest_start_time = entryBuild.getProperties()[ "timeInMillis" ]
    } else {
        earliest_start_time = build.getProperties()[ "timeInMillis" ]
    }

    
    /* first create all jobs */
    for (e in job_map) {
        listener.getLogger().println ( "Adding ${e.value[ 'job_name' ]} to the job_pipeline" )
        if ( e.value.containsKey("ignore_failures") ) {
            jobs[e.key] = new job_pipeline ( e.value[ "job_name" ], entry_node, entryBuild, top_cause,
                                             earliest_start_time, listener, e.value[ "ignore_failures" ] )
        } else {
            jobs[e.key] = new job_pipeline ( e.value[ "job_name" ], entry_node, entryBuild, top_cause,
                                             earliest_start_time, listener )
        }
    }
    
    /* Add sub-job dependencies */
    for (e in job_map) {
        if ( e.value.containsKey("sub_jobs") ) {
            sub_job_list = e.value[ "sub_jobs" ]
            sub_job_list.each { jobs[e.key].add_sub_job( jobs[it] ) }
        }
    }
    
    return jobs
}

'''
    +++++++++++++++++++++++++++++++++++++++++++++++++++
    ++++++++++++++++   Access Scripts  ++++++++++++++++
    +++++++++++++++++++++++++++++++++++++++++++++++++++
'''

/**
 * Using the 'entry_node' as the point of entry, find the list of
 * all the jobs in the pipeline, and print them to the console.
 * If last_builds is set, then also print a list of the URLS to the last
 * build runs - regardless of success of failure
 *
 * @param entry_node Name of the job to use as an entry to the pipeline.
 * @param last_builds boolean flag to indicate if build URLs are required
 */
def print_job_list(entry_node, last_builds = true) {
    job_list = get_job_list(entry_node)
    
    println "The following jobs represent the full pipeline:"
    job_list.each { jb -> println "   - ${jb}" }
    
    if (last_builds) {
        
        println "\n\nThe following are the URLs for the last builds:"
        job_list.each { jb ->
            simpleJobName = path_split(jb)[ 1 ]
            
            atJob = jenkins.model.Jenkins.instance.getItemByFullName(jb)
            if (atJob) {
                urlList = get_last_build_url(simpleJobName, atJob)
                urlList.each{ println "\n${it}" }
            }
        }
        println " "
    }
}

/**
 * Using the 'entry_node' as the point of entry, print the full cause list
 * of the last build
 *
 * @param entry_node Name of the job to use as an entry to the pipeline.
 */
def print_cause_list(entry_node) {
	def causeList = []
	
	atJob = jenkins.model.Jenkins.instance.getItemByFullName(entry_node)
	if (atJob) {
		causeList = get_last_build_causes(atJob)
	}
	
	println("")
	causeList.each { cause ->
		println("$cause\n")
	}
}

/**
 * Using the 'entry_node' as the point of entry, find the list of
 * all the jobs in the pipeline, and fetch a copy of their logs.
 *
 * For each job, copy it's log file to the current jobs workspace
 * in the "logs" sub-folder
 *
 * @param entry_node Name of the job to use as an entry to the pipeline.
 */
def fetch_job_logs(entry_node, fails_only = false) {
    def entry_point = get_job_key( [:], entry_node )
    
    def jobs = build_job_pipeline(entry_node)
    def entry = jobs[entry_point]
    int current_state = entry.get_jenkins_status(may_be_queued=false)
    
    if ( [ entry.Success, entry.Fail ].contains(current_state) ) {
        // The job_map now contains all the jobs, and their associated builds
        entry.get_build_logs(this, fails_only)
    }
}


/**
 * Using the 'entry_node' as the point of entry, find the list of
 * the failed jobs in the pipeline, and fetch a copy of their logs.
 *
 * For each job, copy it's log file to the current jobs workspace
 * in the "logs" sub-folder
 *
 * @param entry_node Name of the job to use as an entry to the pipeline.
 */
def fetch_failed_job_logs(entry_node) {
    fetch_job_logs(entry_node, fails_only = true)
}


/**
 * Using the 'entry_node' as the point of entry, create a map of
 * all the jobs in the pipeline (along with the subjobs they directly call)
 * and print it to the console.
 *
 * @param entry_node Name of the job to use as an entry to the pipeline.
 */
def print_job_map(entry_node) {
    job_map = get_job_map(entry_node)
    
    println "The following job map represents the full pipeline:"
    job_map.each { k, v ->
        jn = v[ 'job_name' ]
        sj = v[ 'sub_jobs' ]
        padding = ' '.padRight(k.size() + 2)
        if (sj.size() == 0) {
            println "\n${k}:[ job_name:${jn} ]"
        } else {
            println "\n${k}:[ job_name:${jn}\n${padding} sub_jobs:${sj} ]"
        }
    }
    
}


/**
 * Using the 'entry_node' as the point of entry, this function will not exit until
 * all jobs in the pipeline have completed.
 * On exit, the function will have set up a Jenkins Environment variable (FINAL_STATUS)
 * which will hold the value 'SUCCESS' or 'FAIL' giving the state of the Pipeline
 * - if any individual job fails, the whole pipeline is deemed to have failed 
 *
 * @param entry_node Name of the job to use as an entry to the pipeline.
 */
def pipeline_joiner(entry_node, may_be_queued=false) {
    def pvStr = "FAIL"
    def entry_point = get_job_key( [:], entry_node )
    
    def jobs = build_job_pipeline(entry_node, may_be_queued)
    def entry = jobs[entry_point]
    int current_state = prev_state = entry.InProgress
    
    while ( (current_state == entry.InProgress)  ||
            (prev_state == entry.InProgress)) {
        sleep (SLEEP_5_SECONDS);
        prev_state = current_state
        current_state = entry.get_jenkins_status(may_be_queued)
        
        if ([ entry.Success, entry.Fail ].contains(current_state) &&
            (prev_state == entry.InProgress)) {
            listener.getLogger().println ( "\nLooks like the pipeline is complete:")
            listener.getLogger().println ( "Clearing the builds before doing a final check ... \n" )
            entry.clear_the_known_builds()
            current_state = entry.EndCheck
        }
    }
    
    if ( current_state == entry.Success ) {
        pvStr = "SUCCESS"
    }
    
    listener.getLogger().println ( "\n\nSetting Final Status to : ${pvStr}" )
    build.addAction(new ParametersAction(new StringParameterValue("FINAL_STATUS", pvStr)))
}

/**
 * Call pipeline_joiner but with my own job as the top level cause
 */
def wait_for_my_pipe(entry_node) {
    top_cause = new java.lang.String("Started by upstream project \"${env.JOB_NAME}\" build number ${env.BUILD_NUMBER}")
    my_cause = extract_jobname_and_build_number(top_cause)
    
    listener.getLogger().println ( "\ntop_cause reset to : ${top_cause}" )
    listener.getLogger().println ( "my_cause reset to : ${my_cause}" )
    
    pipeline_joiner(entry_node, may_be_queued=true)
}


/**
 * Using the 'entry_node' as the point of entry: find the list of all the jobs
 * in the pipeline and create a list of the URLS to the last build runs.
 *
 * Since newline will terminate the Jenkins enironment variable, the list is joined
 * into a string using the character set 'xx--xx' as a seperator so that a jenkins
 * job may post-process it to list with each entry deliniated by a newline
 *
 * On exit, the function will have set up a Jenkins Environment variable (URL_LIST)
 * which will hold the string.
 *
 * @param entry_node Name of the job to use as an entry to the pipeline.
 */
def pipeline_url_list(entry_node, fails_only = false) {
    def pipe_url_list = []
    def entry_point = get_job_key( [:], entry_node )
    
    def jobs = build_job_pipeline(entry_node)
    def entry = jobs[entry_point]
    int current_state = entry.get_jenkins_status(may_be_queued=false)
    
    if ( [ entry.Success, entry.Fail ].contains(current_state) ) {
        // The job_map now contains all the jobs, and their associated builds
        pipe_url_list = entry.get_build_urls(pipe_url_list, fails_only)
    }
    
    urlStr = pipe_url_list.join("xx--xx")
    listener.getLogger().println ( "\n\nURL List is : \n${urlStr}" )
    build.addAction(new ParametersAction(new StringParameterValue("URL_LIST", urlStr)))
}


/**
 * Using the 'entry_node' as the point of entry: find the list of all the jobs
 * in the pipeline and create a list of the URLS to the last failed build runs.
 *
 * Since newline will terminate the Jenkins enironment variable, the list is joined
 * into a string using the character set 'xx--xx' as a seperator so that a jenkins
 * job may post-process it to list with each entry deliniated by a newline
 *
 * On exit, the function will have set up a Jenkins Environment variable (URL_LIST)
 * which will hold the string.
 *
 * @param entry_node Name of the job to use as an entry to the pipeline.
 */
def pipeline_failed_url_list(entry_node) {
   pipeline_url_list(entry_node, fails_only = true )
}


/**
 * Setup the entry_node from the environment variable 'JOB_ENTRY_POINT'
 * Determine which script tp call from the environment variable 'SCRIPT_ENTRY'
 */
def my_cause_list = get_build_causes(build)
top_cause = my_cause_list[0]
listener.getLogger().println ( "\ntop_cause set to : ${top_cause}" )

if ( top_cause.contains("upstream project") ) {
	my_cause += extract_jobname_and_build_number(top_cause)
	listener.getLogger().println ( "\nmy_cause set to : ${my_cause}" )
}

def script_to_call = env.SCRIPT_ENTRY
listener.getLogger().println ( "\nentry_job set to : ${entry_job}" )


"$script_to_call"(entry_job)
