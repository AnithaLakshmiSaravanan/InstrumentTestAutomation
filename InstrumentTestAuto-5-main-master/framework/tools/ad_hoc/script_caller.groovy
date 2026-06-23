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
top_cause = ""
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
        cfxLst = cfx.split("\n")
        cfx = cfxLst[1..-1].join("\n")
        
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
    
    env = build.getEnvironment(listener)
    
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


def get_last_build_log(jobname, atJob) {
    lBld = atJob.getLastBuild()
    
    if (lBld) {
    	jobId = atJob.getLastBuild().getId()
    	outFileName = build.workspace.toString() + "\\logs\\" + jobname.replaceAll("/","-")+ "-${jobId}" + ".log"
        channel = build.workspace.channel
        outFile = new hudson.FilePath(channel, outFileName)
        outStream = outFile.write()
        lBld.writeWholeLogTo( outStream )
        outStream.close()
    }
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


def get_last_build_causes(atJob, getUpStream = true) {
    def causeList = []
    def lBld = atJob.getLastBuild()
    
    if (lBld) {
        jbCL = lBld.getCauses()
        for (jbC in jbCL) {
            causeDesc = jbC.getShortDescription()
            causeList.add(causeDesc)
            if (getUpStream) { getUpstreamCauses(jbC, causeList) }
        }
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


def get_entry_cause ( entry_node ) {
    def job = jenkins.model.Jenkins.instance.getItemByFullName(entry_node)
    
    if (job) {
        jCList = get_last_build_causes(job, false)
       	
       	if (jCList.size() > 0) {
            top_cause = jCList.get(0)
        }
    }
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

    private boolean  report_state = true
    private boolean  ignore_failures = false
    private def job = null
    private boolean  has_subjobs
    private def subjobs = []
    
    String job_name = ""
    def listener = null
    
    /* Default Constructor */
    job_pipeline ( name, listener, ignore_failures=false ) {
        this.has_subjobs = false
        this.job_name = name
        this.job = jenkins.model.Jenkins.instance.getItemByFullName(job_name)
        this.listener = listener
        this.ignore_failures = ignore_failures
    }
    
    /* link the supplied job as a downstream job of this one */
    void add_sub_job ( subjob ) {
        this.has_subjobs = true
        this.subjobs << subjob
    }
    
    void report_once( message ) {
        this.listener.getLogger().println ( message )
        this.report_state = false
    }
    
    /* Get the current status, of this and any downstream jobs.
     * Ignore downstream if the test is Disabled, still in Progress, or Failed
     * 
     * Possible Return values :
     *   - Disabled, InProgress, Success, Fail
     */
    int get_jenkins_status (may_be_queued = true) {
        if ( may_be_queued ) {
            if ( this.job.isInQueue() ) {
                return this.InProgress
            }
        }
        
        if ( ! this.job.isBuildable() ) {
            if ( this.report_state ) { report_once ( "${this.job_name} is Disabled" ) }
            return this.Disabled
        }
        
        if ( this.job.isBuilding() )  {
            if ( this.report_state ) { report_once ( "${this.job_name} is In Progress" ) }
            return this.InProgress
        }
        
        def my_status = this.job.getLastBuild().getResult().toString();
        if ( this.ignore_failures ) { my_status = "SUCCESS" }
        
        def status = this.Success
        if ( my_status == "SUCCESS" ) {
            if ( this.has_subjobs ) {
                for ( sub_job in this.subjobs) {
                    def sub_job_status = sub_job.get_jenkins_status();
                    if ( sub_job_status == this.InProgress ) {
                        return this.InProgress 
                    } else if ( sub_job_status == this.Fail ) {
                        status = this.Fail
                    }
                }
            }
            return status
        }
        
        if ( this.report_state ) { report_once ( "${this.job_name} isn't SUCCESS - Fail" ) }
        return this.Fail
    }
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
 * Using the 'entry_node' as the point of entry, find the list of
 * all the jobs in the pipeline, and fetch a copy of their logs.
 *
 * For each job, copy it's log file to the current jobs workspace
 * in the "logs" sub-folder
 *
 * @param entry_node Name of the job to use as an entry to the pipeline.
 */
def fetch_job_logs(entry_node, fails_only = false) {
    job_list = get_job_list(entry_node)
    
    println "The following represents the pipeline jobs that ran:"
    job_list.each { jb ->
        
        atJob = jenkins.model.Jenkins.instance.getItemByFullName(jb)
        if (atJob) {
            if ((( fails_only ) && (! job_result_is_success(atJob))) ||
                ( ! fails_only)) {
                causeList = get_last_build_causes(atJob)
                if (job_is_from_the_same_root(causeList)) {
                    jobId = atJob.getLastBuild().getId()
                    println "   - ${jb} #${jobId}  : caused by"
                    causeList.each{ println "        - ${it}" }
                    
                    get_last_build_log(jb, atJob)
                }
            }
        }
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
def pipeline_joiner(entry_node) {
    def pvStr = "FAIL"
    
    def job_map = get_job_map( entry_node )
    def entry_point = get_job_key( [:], entry_node )
    
    def jobs = [:]
    
    /* first create all jobs */
    for (e in job_map) {
        if ( e.value.containsKey("ignore_failures") ) {
            jobs[e.key] = new job_pipeline ( e.value[ "job_name" ], listener, e.value[ "ignore_failures" ] )
        } else {
            jobs[e.key] = new job_pipeline ( e.value[ "job_name" ], listener )
        }
    }
    
    /* Add sub-job dependencies */
    for (e in job_map) {
        if ( e.value.containsKey("sub_jobs") ) {
            sub_job_list = e.value[ "sub_jobs" ]
            sub_job_list.each { jobs[e.key].add_sub_job( jobs[it] ) }
        }
    }
    
    def entry = jobs[entry_point]
    int current_state = entry.InProgress
    
    while ( current_state == entry.InProgress ) {
        sleep (SLEEP_5_SECONDS);
        current_state = entry.get_jenkins_status(may_be_queued=false)
    }
    
    if ( current_state == entry.Success ) {
        pvStr = "SUCCESS"
    }
    
    listener.getLogger().println ( "\n\nSetting Final Status to : ${pvStr}" )
    build.addAction(new ParametersAction(new StringParameterValue("FINAL_STATUS", pvStr)))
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
def pipeline_url_list(entry_node, root_check = false, fails_only = false) {
    def pipe_url_list = []
    job_list = get_job_list(entry_node)
    
    job_list.each { jb ->
        simpleJobName = path_split(jb)[ 1 ]
        
        atJob = jenkins.model.Jenkins.instance.getItemByFullName(jb)
        if (atJob) {
            def process_job = true
            if (jb != entry_node) {
                causeList = get_last_build_causes(atJob)
                if ( root_check && (! job_is_from_the_same_root(causeList)) ) {
                    process_job = false
                } else if ( fails_only && job_result_is_success(atJob) ) {
                    process_job = false
                }
            }
            
            if (process_job) {
                jb_urls = get_last_build_url(simpleJobName, atJob)
                pipe_url_list.addAll(jb_urls)
                listener.getLogger().println ( "**** Job url for ${simpleJobName} is : \n${jb_urls}" )
            }

        }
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
   pipeline_url_list(entry_node, root_check = true, fails_only = true )
}


/**
 * Setup the entry_node from the environment variable 'JOB_ENTRY_POINT'
 * Determine which script tp call from the environment variable 'SCRIPT_ENTRY'
 */
def entry_job = env.JOB_ENTRY_POINT
def script_to_call = env.SCRIPT_ENTRY
listener.getLogger().println ( "\nentry_job set to : ${entry_job}" )

get_entry_cause(entry_job)


"$script_to_call"(entry_job)