"""
detect_new_runs.py: detect new Illumina runs that need demultiplexing.

Compares the contents of the raw data directory against the demultiplex directory
to determine which runs are new and ready for processing.
"""

import os

import termcolor

import demux.core
from demux.config import constants
from demux.loggers import demuxLogger


class RawDataDirectory:
    """
    Represents the raw data directory and the runs within it.
    Scans for Illumina run directories that are ready for demultiplexing,
    i.e. contain both RTAComplete.txt and SampleSheet.csv.
    """

    def __init__( self, path: str ) -> None:
        self.path = path
        self.runs = self._scan( )

    def _scan( self ) -> list:
        """
        Scan the raw data directory for Illumina run directories.
        Returns a list of RunIDs.
        """
        runs = [ ]
        for dirName in os.listdir( self.path ):
            if not os.path.isdir( os.path.join( self.path, dirName ) ):   # only directories can be runs; a stray file here would crash is_ready( )
                continue
            if not constants.RUNID_PATTERN.match( dirName ):                                                # not a RunID: a copy, a rename, a leftover. Say so once and leave it alone (#242)
                demuxLogger.warning( f"ignored, not a RunID: {os.path.join( self.path, dirName )}" )
                continue
            runs.append( dirName )
        demuxLogger.info( termcolor.colored( f"Found {len( runs )} runs in {self.path}", color = "light_cyan", attrs = [ "reverse" ] ) )
        return sorted( runs ) # RunIDs start with YYMMDD: oldest first, so a broken run blocks the newer ones predictably

    def is_ready( self, runid: str ) -> bool:
        """
        Check if a run is ready for demultiplexing.
        A run is ready when RTAComplete.txt, CopyComplete.txt and SampleSheet.csv are all present:
        RTAComplete.txt means the sequencer finished, CopyComplete.txt that it finished copying the run here.
        """
        run_path = os.path.join( self.path, runid )
        entries  = os.listdir( run_path )
        missing  = [ marker for marker in ( demux.core.demux.rtaCompleteFile, demux.core.demux.copyCompleteFile, demux.core.demux.sampleSheetFileName ) if marker not in entries ]
        ready    = not missing
        if not ready:
            demuxLogger.warning( f"{runid}: not ready for demultiplexing, waiting for {', '.join( missing )}" )
        return ready


class DemultiplexDirectory:
    """
    Represents the demultiplex directory and the runs within it.

    A run directory is complete when it contains demux.demultiplexCompleteFile, which
    finalize( ) touches after demultiplexing, and no demux.demultiplexFailedFile: the failed
    marker wins, because a VIGASP/NIRD delivery can fail after demultiplexing finished.
    A run directory with neither marker is a run that died mid-way: setup_lock( ) guarantees
    one instance, so at scan time nothing is in progress.
    """

    def __init__( self, path: str ) -> None:
        self.path            = path
        self.runs: list[ str ] = [ ]                                                              # complete runs, RunID without suffix
        self.incomplete_runs: dict[ str, str ] = { }                                                              # RunID -> reason, for runs without the completion marker
        self.pending_deliveries: dict[ str, list[ str ] ] = { }                                                        # RunID -> missing delivery and run markers, for complete runs, informational
        self._scan( )

    def _scan( self ) -> None:
        """
        Scan the demultiplex directory and split run directories into complete and incomplete.
        """
        for dirName in os.listdir( self.path ):
            if not os.path.isdir( os.path.join( self.path, dirName ) ):
                continue
            runid = dirName.removesuffix( constants.DEMULTIPLEX_DIR_SUFFIX )                                   # only a trailing suffix counts: "<RunID>_demultiplex.orig" is not a run directory
            if runid == dirName or not constants.RUNID_PATTERN.match( runid ):                                 # no suffix, or what is left is not a RunID: not ours. Say so once, do not count it and do not hold the queue for it (#242)
                demuxLogger.warning( f"ignored, not a run directory: {os.path.join( self.path, dirName )}" )
                continue

            run_path = os.path.join( self.path, dirName )
            complete = os.path.join( run_path, demux.core.demux.demultiplexCompleteFile )
            failed   = os.path.join( run_path, demux.core.demux.demultiplexFailedFile )

            if os.path.isfile( failed ):                                                            # checked first: a VIGASP/NIRD delivery can fail after DemultiplexComplete.txt was written
                with open( failed, encoding = "utf-8" ) as handle:
                    first_line = handle.readline( ).strip( )
                self.incomplete_runs[ runid ] = first_line or f"{demux.core.demux.demultiplexFailedFile} present"
            elif os.path.isfile( complete ):
                self.runs.append( runid )
                missing = [ marker for marker in ( demux.core.demux.vigaspDeliveryCompleteFile, demux.core.demux.nirdDeliveryCompleteFile, demux.core.demux.runCompleteFile )
                            if not os.path.isfile( os.path.join( run_path, marker ) ) ]
                if missing:
                    self.pending_deliveries[ runid ] = missing
            else:
                self.incomplete_runs[ runid ] = f"no {demux.core.demux.demultiplexCompleteFile}, no {demux.core.demux.demultiplexFailedFile}: killed or crashed outside process_run( )"

        demuxLogger.info( termcolor.colored( f"Found {len( self.runs )} completed runs in {self.path}", color = "light_cyan", attrs = [ "reverse" ] ) )
        if self.incomplete_runs:
            demuxLogger.warning( termcolor.colored( f"Found {len( self.incomplete_runs )} incomplete runs in {self.path}", color = "magenta", attrs = [ "reverse", "bold" ] ) )


def detect_new_runs( rawdata: RawDataDirectory, demultiplex: DemultiplexDirectory ) -> list:
    """
    Compare rawdata and demultiplex directories to find runs that need processing.
    Returns a list of RunIDs that are in rawdata but not yet in demultiplex,
    filtered to only those that are ready for demultiplexing.

    Incomplete runs (a demultiplex directory without the completion marker) are
    reported loudly and excluded: they are neither "done" nor "new", and nothing
    is run on top of a half-built directory. Rerunning one is a manual step.
    """

    rawdata_set     = set( rawdata.runs )
    demultiplex_set = set( demultiplex.runs )
    incomplete_set  = set( demultiplex.incomplete_runs )

    in_rawdata_only     = rawdata_set - demultiplex_set - incomplete_set
    in_demultiplex_only = ( demultiplex_set | incomplete_set ) - rawdata_set

    if in_rawdata_only:
        demuxLogger.warning( termcolor.colored( f"Runs in rawdata but not yet demultiplexed: {in_rawdata_only}", color="magenta", attrs=["reverse"] ) )
    if in_demultiplex_only:
        demuxLogger.warning( termcolor.colored( f"Runs in demultiplex but deleted from rawdata: {in_demultiplex_only}", color="magenta", attrs=["reverse"] ) )

    for runid, reason in demultiplex.incomplete_runs.items( ):
        lines = [ f"INCOMPLETE RUN: {runid}",
                 f"    reason:  {reason}",
                 "    this run is skipped until the incomplete directory is removed:",
                 f"    rm -rvf {os.path.join( demux.core.demux.demultiplexDir, runid + constants.DEMULTIPLEX_DIR_SUFFIX )}* {os.path.join( demux.core.demux.forTransferDir, runid )}*",
               ]
        text = "\n".join( lines )
        demuxLogger.warning( termcolor.colored( text, color="magenta", attrs=["bold"] ) )

    for runid, missing in demultiplex.pending_deliveries.items( ):
        demuxLogger.debug( f"{runid}: demultiplexed, missing markers: {', '.join( missing )}" )

    new_runs   = [ runid for runid in rawdata.runs if runid not in demultiplex.runs and runid not in demultiplex.incomplete_runs ]
    ready_runs = [ runid for runid in new_runs if rawdata.is_ready( runid ) ]

    demuxLogger.info( termcolor.colored( f"{len( rawdata.runs )} in rawdata, {len( demultiplex.runs )} in demultiplex, {len( demultiplex.incomplete_runs )} incomplete, {len( ready_runs )} new runs ready.", color = "light_cyan", attrs = [ "reverse" ] ) )

    if demultiplex.incomplete_runs and ready_runs:                                                  # an incomplete run holds the queue: nothing newer starts until the operator has dealt with it
        held = ", ".join( ready_runs )
        demuxLogger.critical( termcolor.colored( f"{len( ready_runs )} new run(s) held back until the incomplete run(s) above are removed: {held}", color="red", attrs=["bold", "reverse"] ) )
        return [ ]

    if not ready_runs:
        demuxLogger.info("No new runs to process.")

    return ready_runs
