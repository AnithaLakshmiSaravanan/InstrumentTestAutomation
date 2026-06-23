import jenkins.model.*
import jenkins.model.Jenkins
import hudson.model.ParametersAction
import hudson.model.StringParameterValue


class tools {
    def build = null
    def listener = null
    def top_cause = ""
    def my_cause = []
    def env = null
    def entry_job = null
    
    tools(build, listener) {
        this.build = build
        this.listener = listener
        
        this.env = this.build.getEnvironment(listener)
        this.entry_job = this.env.JOB_ENTRY_POINT
        
        /**
         * Setup the entry_node from the environment variable 'JOB_ENTRY_POINT'
         * Determine which script tp call from the environment variable 'SCRIPT_ENTRY'
         */
        def my_cause_list = this.get_build_causes(this.build)
        
        for (cause in my_cause_list) {
            if ((cause.startsWith("Started by user")) || (cause.startsWith("Rebuilds build"))) {
                continue
            } else {
                this.top_cause = cause
                break
            }
        }
        
        if ( this.top_cause == "" ) {
            def fmt = new Formatter()
            this.top_cause = fmt.format("Started by upstream project \"%s\" build number %(,d", this.env.JOB_NAME, this.env.BUILD_NUMBER.toInteger() ).toString()
        }
        
        this.listener.getLogger().println ( "\ntop_cause set to : ${this.top_cause}" )
        if ( this.top_cause.contains("upstream project") ) {
            this.my_cause += extract_jobname_and_build_number(this.top_cause)
            this.listener.getLogger().println ( "\nmy_cause set to : ${this.my_cause}" )
        }
        
        this.listener.getLogger().println ( "\nentry_job set to : ${this.entry_job}" )
    }


    class job_pipeline {
        def Disabled = 0
        def NotStarted = 1
        def Success = 2
        def Unstable = 3
        def Fail = 4
        def Aborted = 5
        def InProgress = 98
        def EndCheck = 99
        
        private def job = null
        private def build = null
        private def jkns_q = null
        private boolean  has_subjobs
        private def subjobs = []
        private def condition = ""
        private def top_cause = ""
        private def earliest_start_time = 0
        private def handled_queued_items = []
        private def tools
        private def already_reported = []
        
        String job_name = ""
        def listener = null
        
        /* Default Constructor */
        job_pipeline ( tools, name, entry_job, entry_build, earliest_start_time, condition="" ) {
            
            this.tools = tools
            this.has_subjobs = false
            
            if ( name[0] == '/' ) {
                this.job_name = name.substring(1)
            } else {
                this.job_name = name
            }
            
            this.job = jenkins.model.Jenkins.instance.getItemByFullName(job_name)
            this.listener = tools.listener
            this.condition = condition
            this.top_cause = tools.top_cause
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
            if ( once &&  !this.already_reported.contains(message) ) {
                this.listener.getLogger().println ( message )
                this.already_reported << message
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
                            def qi_name = qItem.task.getFullName()
                            if ( qi_name == this.job_name ) {
                                def qId = qItem.getId()
                                
                                if ( this.handled_queued_items.contains(qId) ) { return false }
                                
                                def qi_cause_list = this.tools.get_build_causes(qItem)
                                if ( qi_cause_list.contains(this.top_cause) ) {
                                    report ( "isQueued::${this.job_name} : my job is Queued", true )
                                    return true
                                }
                                
                                this.handled_queued_items << qId
                            }
                        } catch (groovy.lang.MissingMethodException e) {
                            // Pipeline subtask tripped us up
                            // Skip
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
        
        boolean was_caused_by_trigger_build(cause_list) {
            for (cauz in cause_list) {
                if ( cauz.contains(this.tools.my_cause[0]) ) {
                    if (cauz.contains(this.top_cause)) {
                        return true
                    } else {
                        return false
                    }
                }
            }
            
            return false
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
                        def cause_list = this.tools.get_build_causes(bld)
                        if ( cause_list.contains(this.top_cause) ) {
                            if ( this.was_caused_by_trigger_build(cause_list) ) { bLst << bld }
                        }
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
            def build_result = this.build.getResult().toString()
            
            switch (build_result) {
                case "SUCCESS":
                    return this.Success
                
                case "UNSTABLE":
                    return this.Unstable
                
                case "FAILURE":
                    return this.Fail
                
                case "ABORTED":
                    return this.Aborted
            }
            
            return this.Fail
        }
        
        
        def clear_the_known_builds() {
            if (this.job_name != this.tools.my_cause[0]){
                this.build = null
            }
            
            if ( this.has_subjobs ) {
                for ( sub_job in this.subjobs) {
                    sub_job.clear_the_known_builds()
                }
            }
        }
        
        /*
         * Check whether this "sub-job" would have run depending on the parent state
         */
        boolean would_have_run(parent_status) {
            switch (this.condition) {
                case "FAILED":
                    return (parent_status == this.Fail)
                
                case "FAILED_OR_BETTER":
                    return ( (parent_status > this.NotStarted) && (parent_status < this.Aborted) )
                
                case "SUCCESS":
                    return (parent_status == this.Success)
                
                case "UNSTABLE":
                    return (parent_status == this.Unstable)
                
                case "UNSTABLE_OR_BETTER":
                    return ( (parent_status > this.NotStarted) && (parent_status < this.Fail) )
                
                case "UNSTABLE_OR_WORSE":
                    return ( (parent_status > this.Success) && (parent_status < this.Aborted) )
            }
            
            return true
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
            
            if (this.has_subjobs) {
                def sj_status = this.Disabled
                
                for (subjob in this.subjobs) {
                    if (subjob.would_have_run(my_status)) {
                        def subjob_status = subjob.get_jenkins_status()
                        
                        if ( subjob_status > sj_status ) {
                            sj_status = subjob_status
                        }
                    }
                }
                
                if (sj_status > my_status) {
                    my_status = sj_status
                }
            }
            
            if ((my_status > this.Success) && (my_status < this.InProgress) )  {
                report ( "${this.job_name} isn't SUCCESS - Fail", true )
                return this.Fail
            }
            
            return my_status
        }
        
        
        def get_build_urls( pipeline_url_list,  fails_only=false ) {
            if ( this.build != null ) {
                def my_status = this.myStatus()
                
                if (( fails_only && (( my_status > this.Success ) && ( my_status < this.Aborted )) ) ||
                    ( ! fails_only )) {
                    def jb_url = this.build.getAbsoluteUrl()
                    def simpleJobName = this.tools.path_split(this.job_name)[ 1 ]
                    
                    pipeline_url_list << jb_url
                    this.listener.getLogger().println ( "**** Job url for ${simpleJobName} is : \n${jb_url}" )
                }
                
                if (this.has_subjobs) {
                    for (subjob in this.subjobs) {
                        if (subjob.would_have_run(my_status)) {
                            pipeline_url_list = subjob.get_build_urls( pipeline_url_list, fails_only )
                        }
                    }
                }
            }
            
            return pipeline_url_list
        }
        
        
        def get_build_logs( fails_only=false ) {
            if ( this.build != null ) {
                def my_status = this.myStatus()
                
                if (( fails_only && (( my_status > this.Success ) && ( my_status < this.Aborted )) ) ||
                    ( ! fails_only )) {
                    def jobId = this.build.getId()
                    def causeList = this.tools.get_build_causes(this.build, true)
                    def outFileName = this.tools.build.workspace.toString() + File.separator +  "logs" + File.separator + this.job_name.replaceAll("/","-")+ "-${jobId}" + ".log"
                    def channel = this.tools.build.workspace.channel
                    def outFile = new hudson.FilePath(channel, outFileName)
                    def outStream = outFile.write()
                    this.build.writeWholeLogTo( outStream )
                    outStream.close()
                }
                
                if (this.has_subjobs) {
                    for (subjob in this.subjobs) {
                        if (subjob.would_have_run(my_status)) {
                            subjob.get_build_logs( fails_only )
                        }
                    }
                }
            }
        }
    }


    /*
        ++++++++++++++++++++++++++++++++++++++++++++++++++++
        ++++++++++++++++   Utility Scripts  ++++++++++++++++
        ++++++++++++++++++++++++++++++++++++++++++++++++++++
    */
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
                            def sjId = ""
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
                                projects.split( "," ).each { job ->
                                    sjId = "${job}".trim()
                                    subJobMap."${sjId}" = "${condition}"
                                }
                            } else {
                                sjId = "${projects}".trim()
                                subJobMap."${sjId}" = "${condition}"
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
                def spL = parent_path.split("/")
                spL.each { tkn -> pathList.add( tkn ) }
            } else {
                pathList.add( parent_path )
            }
        }
        
        if (new_job_path.startsWith("/")) { pathList = [] }
        
        def njList = new_job_path.split("/")
        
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
        def subJobMap = [:]
        def jobPath = ""
        def simpleJobName = ""
        
        (jobPath, simpleJobName) = path_split(jobname)
        
        def atJob = jenkins.model.Jenkins.instance.getItemByFullName(jobname)
        
        if (atJob) {
            def cfn =  atJob.getConfigFile()
            
            def cfx = cfn.asString().replaceAll("\r","")
            def cxml = new XmlParser().parseText(cfx)
            
            assert cxml instanceof groovy.util.Node
            assert cxml.builders instanceof groovy.util.NodeList
            assert cxml.publishers instanceof groovy.util.NodeList
            
            def nLst = [cxml.builders, cxml.publishers]
            
            def sjM = extract_subjobs(nLst)
            
            if (sjM.size() > 0) {
                sjM.each { k, v ->
                    def key = job_path_absolute( jobPath, k )
                    subJobMap."${key}" = "${v}"
                }
            }
        }
        
        return subJobMap
    }
    
    
    def get_job_key(job_map, job){
        def simpleJobName = ""
        def simple_key = ""
        def dummy = ""
        (dummy, simpleJobName) = path_split(job)
        simple_key = simpleJobName.toLowerCase()
        def key = simple_key
        def i = 1
        
        while (job_map.containsKey(key)) {
            i++
            key = simple_key + "_" + i.toString()
        }
        
        return key
    }
    
    
    def map_the_pipe(entry_node) {
        def completed_job_list = []
        def job_map = [ : ]
        def job_key_map = [ : ]
        
        def jk = get_job_key(job_map, entry_node)
        job_map[ jk ] = [ job_name:entry_node, sub_jobs:[] ]
        job_key_map[ entry_node ] = jk
        
        def to_do_list = [entry_node]
        
        while ( to_do_list.size() > 0 ) {
            // always do the job at the head of the list
            def this_job = to_do_list[0]
            def this_job_key = job_key_map[ this_job ]
            
            // and remove it from the list
            to_do_list.removeAt( 0 )
            def sjMap = processJob( this_job )
            
            // add the job just process to the completed list
            completed_job_list.add( this_job )
            
            // add the subJobs just received to the list of jobs to process
            sjMap.each { sJob, cond ->
                if ((! completed_job_list.contains( sJob )) &&
                    ( ! to_do_list.contains( sJob )) &&
                    ( sJob != this.env.JOB_NAME )) {
                    to_do_list.add( sJob )
                    
                    def sjKey = get_job_key(job_map, sJob)
                    job_map[ sjKey ] = [ job_name:sJob, sub_jobs:[], condition:cond]
                    
                    job_key_map[ sJob ] = sjKey
                    
                    def jm = job_map[ this_job_key ]
                    jm[ 'sub_jobs' ].add( sjKey )
                }
            }
        }
        
        return [ completed_job_list, job_map ]
    }
    
    
    def get_job_list(entry_node) {
        return map_the_pipe( entry_node )[0]
    }
    
    
    def get_job_map(entry_node) {
        return map_the_pipe( entry_node )[ 1 ]
    }
    
    
    def get_last_build_url(simpleJobName, atJob) {
        def urlList = []
        def lBld = atJob.getLastBuild()
        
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
            def uSCs = cause.getUpstreamCauses()
            for (uSC in uSCs) {
                causeList.add(uSC.getShortDescription())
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
            def atJob = jenkins.model.Jenkins.instance.getItemByFullName(jb)
            
            if ( atJob && ( atJob.isInQueue() || atJob.isBuilding() )) { return true }
        }
        
        return false
    }
    
    
    def delete_builds_and_reset_number_number(entry_node){
        def job = jenkins.model.Jenkins.instance.getItemByFullName(entry_node)
        
        if (job) {
            job.getBuilds().each { it.delete() }
            job.nextBuildNumber = 1
            job.save()
        }
    }
    
    def extract_jobname_and_build_number( cause_string ) {
        def extract = []
        if ( cause_string.contains("upstream project") ) {
            def matcher = cause_string =~/"(.+)".*build number ([0-9,]+)$/
            extract.add( matcher[0][1] )
            extract.add( matcher[0][2].replaceAll(',','').toInteger() )
        }
        
        return extract
    }
    
    
    def job_is_from_the_same_root(causeList) {
        def retVal = false
        
        if (this.top_cause.size() == 0) {
            // if we don't have a top_cause assume root is the same
            retVal = true
        } else if (causeList.contains(this.top_cause)) {
            retVal = true
        }
        
        return retVal
    }
    
    
    def job_result_is_success(atJob) {
        return (atJob.getLastBuild().getResult() == hudson.model.Result.SUCCESS)
    }
    
    
    def build_job_pipeline(entry_node, may_be_queued=false) {
        def job_map = get_job_map( entry_node )
        def jobs = [:]
        def entryBuild = null
        def earliest_start_time = 0
        
        /* Find the Root Build, and the start time */
        def entryJob = jenkins.model.Jenkins.instance.getItemByFullName(entry_node)
        
        if ( this.my_cause.size() > 0 ) {
            if (entry_node == this.my_cause[ 0 ] ) {
                entryBuild = entryJob.getBuildByNumber(this.my_cause[ 1 ])
            }
        }
        
        if (( entryBuild == null ) && (!may_be_queued)) {
            entryBuild = entryJob.getLastBuild()
        }
        
        if (entryBuild) {
            earliest_start_time = entryBuild.getProperties()[ "timeInMillis" ]
        } else {
            earliest_start_time = this.build.getProperties()[ "timeInMillis" ]
        }
    
        
        /* first create all jobs */
        for (e in job_map) {
            jobs[e.key] = new job_pipeline ( this, e.value[ "job_name" ], entry_node, entryBuild,
                                             earliest_start_time, e.value[ "condition" ] )
        }
        
        /* Add sub-job dependencies */
        for (e in job_map) {
            if ( e.value.containsKey("sub_jobs") ) {
                def sub_job_list = e.value[ "sub_jobs" ]
                sub_job_list.each { jobs[e.key].add_sub_job( jobs[it] ) }
            }
        }
        
        return jobs
    }
}


/*
    +++++++++++++++++++++++++++++++++++++++++++++++++++
    ++++++++++++++++   Access Scripts  ++++++++++++++++
    +++++++++++++++++++++++++++++++++++++++++++++++++++
*/

/**
 * Using the 'entry_node' as the point of entry, find the list of
 * all the jobs in the pipeline, and print them to the console.
 * If last_builds is set, then also print a list of the URLS to the last
 * build runs - regardless of success of failure
 *
 * @param entry_node Name of the job to use as an entry to the pipeline.
 * @param last_builds boolean flag to indicate if build URLs are required
 */
def print_job_list(build, listener, entry_node, last_builds = true) {
    def myTools = new tools(build, listener)
    def job_list = myTools.get_job_list(entry_node)
    
    println "The following jobs represent the full pipeline:"
    job_list.each { jb -> println "   - ${jb}" }
    
    if (last_builds) {
        
        println "\n\nThe following are the URLs for the last builds:"
        job_list.each { jb ->
            def simpleJobName = path_split(jb)[ 1 ]
            
            def atJob = jenkins.model.Jenkins.instance.getItemByFullName(jb)
            if (atJob) {
                urlList = myTools.get_last_build_url(simpleJobName, atJob)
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
	
	def atJob = jenkins.model.Jenkins.instance.getItemByFullName(entry_node)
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
def fetch_job_logs(build, listener, entry_node, fails_only = false) {
    def myTools = new tools(build, listener)
    def entry_point = myTools.get_job_key( [:], entry_node )
    
    def jobs = myTools.build_job_pipeline(entry_node)
    def entry = jobs[entry_point]
    int current_state = entry.get_jenkins_status(may_be_queued=false)
    
    if ( [ entry.Success, entry.Fail ].contains(current_state) ) {
        // The job_map now contains all the jobs, and their associated builds
        entry.get_build_logs( fails_only )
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
def fetch_failed_job_logs(build, listener, entry_node) {
    fetch_job_logs(build, listener, entry_node, fails_only = true)
}


/**
 * Using the 'entry_node' as the point of entry, create a map of
 * all the jobs in the pipeline (along with the subjobs they directly call)
 * and print it to the console.
 *
 * @param entry_node Name of the job to use as an entry to the pipeline.
 */
def print_job_map(build, listener, entry_node) {
    def myTools = new tools(build, listener)
    def job_map = myTools.get_job_map(entry_node)
    
    println "The following job map represents the full pipeline:"
    job_map.each { k, v ->
        def jn = v[ 'job_name' ]
        def sj = v[ 'sub_jobs' ]
        def cd = v[ 'condition' ]
        def padding = ' '.padRight(k.size() + 2)
        if (sj.size() == 0) {
            println "\n${k}:[ job_name:${jn}   condition:${cd} ]"
        } else {
            println "\n${k}:[ job_name:${jn}   condition:${cd}\n${padding} sub_jobs:${sj} ]"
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
def pipeline_joiner(build, listener, entry_node, may_be_queued=false) {
    def myTools = new tools(build, listener)

    def pvStr = "FAIL"
    def entry_point = myTools.get_job_key( [:], entry_node )
    
    def jobs = myTools.build_job_pipeline(entry_node, may_be_queued)
    def entry = jobs[entry_point]
    int prev_state = entry.InProgress
    int current_state = prev_state
    
    while ( (current_state == entry.InProgress)  ||
            (prev_state == entry.InProgress)) {
        sleep (5000);
        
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
def wait_for_my_pipe(build, listener, entry_node) {
    pipeline_joiner(build, listener, entry_node, may_be_queued=true)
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
def pipeline_url_list(build, listener, entry_node, fails_only = false) {
    def myTools = new tools(build, listener)
    def pipe_url_list = []
    def entry_point = myTools.get_job_key( [:], entry_node )
    def jobs = myTools.build_job_pipeline(entry_node)
    def entry = jobs[entry_point]
    int current_state = entry.get_jenkins_status(may_be_queued=false)

    if ( [ entry.Success, entry.Fail ].contains(current_state) ) {
        // The job_map now contains all the jobs, and their associated builds
        pipe_url_list = entry.get_build_urls(pipe_url_list, fails_only)
    }
    
    def urlStr = pipe_url_list.join("xx--xx")
    listener.getLogger().println ( "\n\nURL List is : \n${pipe_url_list.join('\n')}" )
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
def pipeline_failed_url_list(build, listener, entry_node) {
   pipeline_url_list(build, listener, entry_node, fails_only = true )
}

/**
 * Trigger a downstream job with all the current build parameters
 * and an additional parameter of GITHUB_REPO_PATH based on the current executor number
 */
def trigger_build_pipeline(build, listener, entry_node) {
    def param_list = []
    def env = build.getEnvironment(listener)
    
    def ghrp= env.GITHUB_REPO_PATH
    def exec_id = "${env.EXECUTOR_NUMBER}".toInteger() + 1
    
    /* get the current parameters */
    def param_actions = build.getActions(hudson.model.ParametersAction)
    param_actions.each { params ->
        if (params.getDisplayName() == "Parameters")
        {
            def pl = params.getAllParameters()
            pl.each { param ->
                listener.getLogger().println ( "Parameter ${param.name} has value ${param.getValue()}" )
                param_list << param
            }
        }
    }
    
    /* calulate the required Github Repo Build Path */
    def repo_path = new StringParameterValue('GITHUB_REPO_PATH',  ghrp + "${exec_id }")
    param_list << repo_path
    
    /* configure the down-stream job, cause and paramters */
    def job = jenkins.model.Jenkins.instance.getItemByFullName(entry_node)
    def paramsAction = new ParametersAction(param_list)
    def cause = new hudson.model.Cause.UpstreamCause(build)
    def causeAction = new hudson.model.CauseAction(cause) 
    
    /* trigger the downstream job */
    hudson.model.Hudson.instance.queue.schedule(job, 0, causeAction, paramsAction)
}
