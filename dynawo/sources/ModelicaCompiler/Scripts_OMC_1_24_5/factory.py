# -*- coding: utf-8 -*-

# Copyright (c) 2015-2019, RTE (http://www.rte-france.com)
# See AUTHORS.txt
# All rights reserved.
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, you can obtain one at http://mozilla.org/MPL/2.0/.
# SPDX-License-Identifier: MPL-2.0
#
# This file is part of Dynawo, an hybrid C++/Modelica open source time domain
# simulation tool for power systems.

import sys
import itertools
import re
from dataContainer import *
from utils import *

ADEPT_SUFFIX= "_adept "
ADEPT_DOUBLE= "adept::adouble"
# Complex types whose adept version is defined once in DYNModelManagerOwnFunctions.h (namespace DYN)
GLOBAL_ADEPT_COMPLEX_TYPES = ["Complex",
                              "Modelica_ComplexBlocks_Interfaces_ComplexInput", "Modelica_ComplexBlocks_Interfaces_ComplexOutput",
                              "Dynawo_Connectors_ComplexPerUnitInput", "Dynawo_Connectors_ComplexPerUnitOutput",
                              "Dynawo_Connectors_ComplexVoltagePuInput", "Dynawo_Connectors_ComplexVoltagePuOutput",
                              "Dynawo_Connectors_ComplexCurrentPuInput", "Dynawo_Connectors_ComplexCurrentPuOutput",
                              "Dynawo_Types_ComplexCurrentPu", "Dynawo_Types_ComplexVoltagePu"]


def cmp_to_key_dynawo(mycmp):
    """Convert a cmp= function into a key= function"""
    class K(object):
        __slots__ = ['obj']
        def __init__(self, obj, *args):
            self.obj = obj
        def __lt__(self, other):
            return mycmp(self.obj, other.obj) < 0
        def __gt__(self, other):
            return mycmp(self.obj, other.obj) > 0
        def __eq__(self, other):
            return mycmp(self.obj, other.obj) == 0
        def __le__(self, other):
            return mycmp(self.obj, other.obj) <= 0
        def __ge__(self, other):
            return mycmp(self.obj, other.obj) >= 0
        def __ne__(self, other):
            return mycmp(self.obj, other.obj) != 0
        def __hash__(self):
            raise TypeError('hash not implemented')
    return K
##
# ZeroCrossingFilter class : take G data, read and prepare them to be used in factory
#
class ZeroCrossingFilter:
    ##
    # default constructor
    # @param self : object pointer
    # @param reader : object that reads input files
    def __init__(self, reader):
        ## object that read input files
        self.reader = reader
        ## List of lines that constitutes the G equation descriptions
        self.function_zero_crossing_description_raw_func = []
        ## List of lines that constitutes the G equations
        self.function_zero_crossings_raw_func = []
        ## number of zero crossing/G equations
        self.number_of_zero_crossings = 0

    ##
    # returns the lines that constitues the body of G equations descriptions
    # @param self : object pointer
    # @return list of lines
    def get_function_zero_crossing_description_raw_func(self):
        return self.function_zero_crossing_description_raw_func

    ##
    # returns the lines that constitues the body of G equations
    # @param self : object pointer
    # @return list of lines
    def get_function_zero_crossings_raw_func(self):
        return self.function_zero_crossings_raw_func

    ##
    # returns the number of zero crossing
    # @param self : object pointer
    # @return number of zero crossing
    def get_number_of_zero_crossings(self):
        return self.number_of_zero_crossings

    ##
    # remove fictitious when equations
    # @param self : object pointer
    def create_function_zero_crossing_description_raw_func_and_detect_fictitious_root(self):
        # Filtering the body lines of the function
        def filter_desc_data(line):
            if "return res[i];" not in line \
               and 'return "empty";' not in line\
               and "static const int" not in line \
               and "*out_EquationIndexes" not in line : return True
            return False

        filtered_func = []
        filtered_iter = filter( filter_desc_data, self.reader.function_zero_crossing_description_raw_func.get_body() )
        filtered_func = list(filtered_iter)


        indexes_to_filter = []
        self.number_of_zero_crossings = -2 #to ignore opening and closing {
        nb_zero_crossing_tot = -1; #to ignore opening {
        for line in filtered_func :
            if "time > 999999.0" not in line and "delayZeroCrossing" not in line:
                self.function_zero_crossing_description_raw_func.append(line)
                self.number_of_zero_crossings +=1
            else:
                indexes_to_filter.append(nb_zero_crossing_tot)
                if "static const char *res[] =" in line and "}" not in line: #this is the first g equation and there is more than 1 equation
                    self.function_zero_crossing_description_raw_func.append("static const char *res[] = {\n")
                elif "static const char *res[] =" not in line and "}" in line: #this is the last g equation
                    self.function_zero_crossing_description_raw_func.append("  };\n")
            nb_zero_crossing_tot +=1
        return indexes_to_filter

    ##
    # remove fictitious when equations
    # @param self : object pointer
    def remove_fictitious_gequation(self):
        indexes_to_filter = self.create_function_zero_crossing_description_raw_func_and_detect_fictitious_root()

        # Filtering the body lines of the function
        def filter_eq_data(line):
            if "TRACE_PUSH" not in line \
                and "TRACE_POP" not in line \
                and "return 0;" not in line \
                and "data->simulationInfo->callStatistics.functionZeroCrossings++" not in line : return True
            return False
        filtered_func = []
        filtered_iter = filter( filter_eq_data, self.reader.function_zero_crossings_raw_func.get_body() )
        filtered_func = list(filtered_iter)

        nb_zero_crossing_tot = 0;
        variable_to_filter = []
        for line in filtered_func :
            if "gout" in line:
                if nb_zero_crossing_tot in indexes_to_filter:
                    variable_to_filter.extend(find_all_temporary_variable_in_line(line))
                nb_zero_crossing_tot +=1
        nb_zero_crossing_tot = 0;
        current_index = 0;
        for line in filtered_func :
            if "gout" in line:
                if nb_zero_crossing_tot in indexes_to_filter:
                    nb_zero_crossing_tot +=1
                    continue
                line = line.replace("gout[%s" % nb_zero_crossing_tot, "gout[%s" % current_index)
                nb_zero_crossing_tot +=1
                current_index+=1
            if any(ext in line for ext in variable_to_filter):
                continue
            line = replace_var_names(line)
            self.function_zero_crossings_raw_func.append(line)


##
# Factory class: take datas, read and prepare them to print them in new file
#
class Factory:
    ##
    # default constructor
    # @param self : object pointer
    # @param reader : object that reads input files
    def __init__(self, reader):
        ## object that read input files
        self.reader = reader

        ## All variables of the system : algebraic/state/alias
        self.list_all_vars =[]
        ## variables of the system (same as list_all_vars without alias)
        self.list_vars_syst = []

        ## List of derivatives variables
        self.list_vars_der = []
        ## List of discrete variables
        self.list_vars_discr = []
        ## List of ALL discrete variables (including booleans)
        self.list_all_vars_discr = []
        ## Number of discrete variables
        self.nb_z = 0
        ## List of internal variables
        self.list_vars_int = []
        ## List of real parameters (external and internal)
        self.list_params_real = []

        ## List of boolean parameters (external and internal)
        self.list_params_bool = []

        ## List of integer parameters (external and internal)
        self.list_params_integer = []

        ## List of string parameters (external and internal)
        self.list_params_string = []

        ## List of boolean variables
        self.list_vars_bool = []
        ## List of boolean variables defining when conditions
        self.list_vars_when = []
        ## List of dummy variables
        self.list_vars_dummy = []

        ## List of name of discrete variables
        self.list_name_discrete_vars = []
        ## List of name of integer variables
        self.list_name_integer_vars = []

        ## List of all boolean items
        self.list_all_bool_items = []

        ## Dictionary complex calculated variable name=>indexes of calculated variables required to compute it
        self.dic_calc_var_recursive_deps = {}
        ## Dictionary calculated variable name=>sorted indexes of the system variables read by its body
        self.calc_var_direct_indexes = {}
        ## Dictionary complex calculated variable name=>index
        self.dic_calc_var_index = {}

        ## List of functions which should not be written in output files
        self.erase_func = []

        ## List of elements
        self.list_elements = []

        ## List of all equations
        self.list_all_equations = []
        ## List of equations evaluating variables
        self.list_eq_syst = []
        # Map of reinit equations for continuous variables
        self.map_eq_reinit_continuous = {}
        # Map of reinit equations for discrete variables
        self.map_eq_reinit_discrete = {}
        # List of adept types
        self.list_adept_structs = []

        ## List of warnings
        self.list_warnings = []
        ## Number of equations of the system
        self.nb_eq_dyn = 0
        ## Number of residuals of OpenModelica that only exist for the external variables (dummy1, dummy2, ...)
        self.nb_fictitious_residuals = 0

        ## List of root function identified in the model
        self.list_root_objects = []
        ## Number of root function identified in the model
        self.nb_root_objects = []
        ## List of when root function  to filter
        self.list_when_eq_to_filter = []
        ## List of discrete equations identified in the model
        self.list_z_equations = []
        ## List of integer equations identified in the model
        self.list_int_equations = []

        ## List of equations to add in setY0 function
        self.list_for_sety0 = []
        ## List of equations to add in setY0 function
        self.list_for_callcustomparametersconstructors = []
        ## List of equations to add in setFOmc function
        self.list_for_setf = []
        ## List of equations to add in evalMode function
        self.list_for_evalmode = []
        ## List of equations to add in setZ function
        self.list_for_setz = []
        ## List of equations to add in collectSilentZ function
        self.list_for_collectsilentz = []
        ## List of equations to add in setG function
        self.list_for_setg = []
        ## List of equations to add in initRpar function
        self.list_for_initrpar = []
        ## List of equations to add in setupDataStruc function
        self.list_for_setupdatastruc = []
        ## List of equations to add in evalFAdept function
        self.list_for_evalfadept = []
        ## List of external functions that should be redefined for adept
        self.list_for_evalfadept_external_call = []
        ## List of external functions that should be redefined for adept
        self.list_for_evalfadept_external_call_headers = []
        ## Functions already processed for adept external call (persistent across multiple calls to prepare_for_evalfadept_external_call)
        self.adept_external_calls_done = []
        ## List of equations to add in setSharedParamsDefault function
        self.list_for_setsharedparamsdefault = []
        ## List of equations to add in setParams function
        self.list_for_setparams = []
        ## List of equations to add in externalCalls function
        self.list_for_externalcalls = []
        ## List of equations to add in externalCallsHeader function
        self.list_for_externalcalls_header =[]
        ## List of equations to add in evalStaticYType_omc function
        self.list_for_evalstaticytype = []
        ## List of equations to add in evalDynamicYType_omc function
        self.list_for_evaldynamicytype = []
        ## List of equations to add in evalStaticFType function
        self.list_for_evalstaticftype = []
        ## List of equations to add in evalDynamicFType function
        self.list_for_evaldynamicftype = []
        ## List of equations to add in setVariables function
        self.list_for_setvariables = []
        ## List of equations to add in defineParameters function
        self.list_for_defineparameters = []
        ## List of equations to add in evalJt function
        self.list_for_evaljt = []
        ## Blocks computing the shared jacobian->tmpVars, one per function of the *_12jac.c file
        self.list_shared_jacobian_blocks = []
        ## List of lines that constitutes the body of evalJacobianColumn
        self.list_for_evaljacobiancolumn = []
        ## List of lines that constitutes the body of getJacobianStructure
        self.list_for_getjacobianstructure = []
        ## List of equations to add in defineElements function
        self.list_for_defelem = []
        ## List of equations to define literal constants
        self.list_for_literalconstants = []
        ## List of equations to define warnings
        self.list_for_warnings = []
        ## List of equations to define warnings
        self.list_for_parameters_warnings = []
        ## List of formula of equations to define setFequations function
        self.listfor_setfequations = []
        ## List of formula of root equations to define setGequations function
        self.list_for_setgequations = []
        ## List of equations identified in _16dae file
        self.list_eq_maker_16dae = []
        ## List of equations to add in evalCalculatedVars
        self.list_for_evalcalculatedvars = []
        ## List of equations to add in evalCalculatedVarI
        self.list_for_evalcalculatedvari = []
        ## List of equations to add in evalCalculatedVarIAdept
        self.list_for_evalcalculatedvariadept = []
        ## List of equations to add in getIndexesOfVariablesUsedForCalculatedVarI
        self.list_for_getindexofvarusedforcalcvari = []

        ## List of variables definitions for generic header
        self.list_for_definition_header = []

        ## List of external call, called since setFomc
        self.list_call_for_setf =[]
        ## List of external call, called since setFomc
        self.list_additional_equations_from_call_for_setf =[]
        ## List of external call, called since setZomc
        self.list_call_for_setz =[]

        ## fictitious G equation filter
        self.zc_filter = ZeroCrossingFilter(self.reader)

        ## modes structure objects
        self.modes = Modes()
        ## number of existing relations (in the code generated by OM)
        self.nb_existing_relations = 0
        ## relationx index used by omc to the equivalent relation index in dynawo
        self.omc_relation_index_2_dynawo_relations_index = {}
        ## number of relations created by the Python scripts
        self.nb_created_relations = 0

        ## constant used to dump a line with an assignment
        self.assignment_format = "  %s = %s;\n"
        ## constant used to dump a comment with a omc function name
        self.ptrn_f_name ="  // ----- %s -----\n"

    ##
    # Getter to obtain the number of dynamic equations
    # @param self : object pointer
    # @return number of dynamic equations
    def get_nb_eq_dyn(self):
        return self.nb_eq_dyn

    ##
    # Getter to obtain the number of calculated variables
    # @param self : object pointer
    # @return number of calculated variables
    def get_nb_calculated_variables(self):
        return len(self.reader.list_calculated_vars)

    ##
    # Getter to obtain the number of constant variables
    # @param self : object pointer
    # @return number of constant variables
    def get_nb_const_variables(self):
        return len(self.reader.list_complex_const_vars)

    ##
    # Getter to obtain all the equations defining the model
    # @param self : object pointer
    # @return list of equations
    def get_list_eq_syst(self):
        return self.list_eq_syst

    ##
    # Getter to obtain the number of modes
    # @param self : object pointer
    # @return number of modes
    def get_nb_modes(self):
        nb = len(self.modes.relations) + len(self.modes.modes_discretes)
        if self.create_additional_relations():
            nb += len(self.modes.created_relations)
        return nb

    def get_nb_delays(self):
        return len(self.reader.list_delay_defs)

    def keep_continous_modelica_reinit(self):
        return True

    ##
    # Indicates if additional relations should be created by the Python scripts
    # @param self : object pointer
    # @return boolean - true if additional relations should be created
    def create_additional_relations(self):
        return True

    ##
    # Getter to obtain all the equations linked with Modelica reinit for continuous variables
    # @param self : object pointer
    # @return list of equations
    def get_map_eq_reinit_continuous(self):
        return self.map_eq_reinit_continuous

    ##
    # Getter to obtain all the equations linked with Modelica reinit for discrete variables
    # @param self : object pointer
    # @return list of equations
    def get_map_eq_reinit_discrete(self):
        return self.map_eq_reinit_discrete

    ##
    # For each variables, give an index useful for omc array, initial value
    # Sort variables by type
    # @param self : object pointer
    # @return
    def build_variables(self):
        # ---------------------------------------------------------
        # Improvement of information on variables
        # ---------------------------------------------------------
        # Warning: the treatments done by these 3 functions (of the reader) could be put back here, they do not belong
        # in the reader.

        # Set if the variables is internal or not
        initial_defined = self.reader.initial_defined

        list_vars_read = self.reader.list_vars
        for var in list_vars_read:
            if var.get_name() in initial_defined:
                var.set_internal(True)
            else:
                var.set_internal(False)


        # ----------------------------------------------
        # Merging
        # ----------------------------------------------
        # ... We group some vars into categories.
        # For filters, see dataContainer.py
        self.list_vars_der = list(filter (is_der_real_var, list_vars_read)) # Derived from state vars
        self.list_vars_discr =  list(filter(is_discrete_real_var, list_vars_read)) # Vars discrete real
        self.list_vars_int =  list(filter(is_integer_var, list_vars_read)) # Vars integer
        self.list_vars_bool =  list(filter(is_bool_var, list_vars_read)) # Vars boolean
        self.list_vars_when =  list(filter(is_when_var, list_vars_read)) # Vars when (bool & "$whenCondition")
        self.list_vars_dummy =  list(filter(is_dummy_var, list_vars_read))

        self.list_params_real =  list(filter(is_param_real, list_vars_read)) # Real Params (all)

        self.list_params_bool =  list(filter(is_param_bool, list_vars_read)) # Params booleans (all)

        self.list_params_integer =  list(filter(is_param_integer, list_vars_read)) # Full Params (all)
        self.list_params_string =  list(filter(is_param_string, list_vars_read)) # Params string (all)

        mandatory_params = self.reader.mandatory_params
        all_params = self.list_params_real + self.list_params_bool + self.list_params_integer + self.list_params_string
        name_to_param = {p.get_name(): p for p in all_params}
        for par in all_params:
            is_mandatory = par.get_name() in mandatory_params
            par.set_mandatory(is_mandatory)
            # A mandatory parameter has no default value: ignore the default start value (0) added by OMC >= 1.24
            if is_mandatory:
                par.set_use_start("false")
            if is_mandatory and par.get_alias_name():
                alias = name_to_param.get(par.get_alias_name())
                if alias is not None:
                    alias.set_mandatory(True)
                    alias.set_use_start("false")

        ## Removing of WhenVar bool variables, we only keep "real" boolean variables
        tmp_var = []
        for var in self.list_vars_bool:
            if var not in self.list_vars_when:
                tmp_var.append(var)
        self.list_vars_bool = tmp_var

        # -----------------------------------
        # Grouping of the vars of the system
        # -----------------------------------
        # ... groups the vars of the system of equations to be solved, that is to say
        # ... the vars diff + vars alg continuous (but not the derivatives of the vars diff).

        # - If an output var  represents another var (via an alias) which is supposed to
        # appear in the system, the output var enters the system,
        # but not the var it represents.
        # - If an output var is equal to a var of the equation system (without alias):
        #       In the "equation" part of *.mo, we have "output_var = var" but
        #       no alias is created by omc. The equation "output_var = var" is then in
        #       the main *.c file.
        # This output var must be in the output vars, but not in the vars
        #       of the equation system: we will find this var in the methode "setOomc()",
        #       but noy in "names()"
        #
        #     To sum up :
        # For output vars, only those that are aliases enter
        # in the system, the others come out.
        #

        self.list_vars_syst = list(filter(is_syst_var, list_vars_read))
        tmp_list = []
        for var in self.list_vars_syst:
            if var not in self.reader.list_calculated_vars and not is_ignored_var(var.get_name()):
                tmp_list.append(var)
        self.list_vars_syst = tmp_list
        self.list_all_vars = filter(is_var, list_vars_read)
        tmp_list = []
        for var in self.list_all_vars:
            if var not in self.list_vars_when and not is_ignored_var(var.get_name()):
                tmp_list.append(var)
        self.list_all_vars = tmp_list
        self.list_all_vars_discr = self.list_vars_discr + self.list_vars_bool
        self.nb_z = self.reader.nb_discrete_vars

        ## type of each variables
        self.var_by_type = {}
        for var in list_vars_read:
            type_var = var.get_type()
            self.var_by_type[var.get_name()] = type_var

        self.list_all_bool_items = self.list_vars_bool + self.list_params_bool

        # ------------------------------------------------------------------
        # We gather the var --> x[i], xd[i]
        # ------------------------------------------------------------------
        # ... The state vars, state var derivatives, discrete vars and parametres can,
        # in some functions of DYNAWO (evalFAdept (...)), be
        # designated by another expression:
        #    - state vars : var --> x[i]
        #    - state var derivatives: der(var) --> xd[i]
        # The following gives this expression for each type of vars
        # ------------------------------------------------------------------------
        for v in self.list_all_vars:
            v.set_dyn_type()

        i = 0
        for v in self.list_vars_der:
            v.set_dynawo_name( "xd[%s]" % str(i) )
            i += 1

        i = 0
        for v in self.list_all_vars_discr:
            v.set_dynawo_name( "z[%s]" % str(i) )
            if (v not in self.list_vars_bool):
                v.set_discrete_dyn_type()
            i += 1

        i = 0
        for v in self.list_vars_int:
            v.set_dynawo_name( "i[%s]" %str(i) )
            i += 1

        i = 0
        for v in self.list_vars_syst:
            if v.get_name() in self.reader.auxiliary_vars_counted_as_variables : continue
            v.set_dynawo_name( "x[%s]" % str(i) )
            i += 1

        i = 0
        # only for real parameters!
        for v in self.list_params_real:
            v.set_dynawo_name( "rpar[%s]" % str(i) )
            i += 1

        # Assignement of the type "FLOW" to certain vars thanks to information from the reader
        list_flow_vars = self.reader.list_flow_vars
        for v in self.list_all_vars :
            if v.get_name() in self.reader.auxiliary_vars_counted_as_variables : continue
            var_name = v.get_name()
            if var_name in list_flow_vars :
                v.set_flow_dyn_type()

        # List of names of discrete vars
        for v in self.list_all_vars_discr:
            self.list_name_discrete_vars.append( v.get_name() )

        # List of names of integer vars
        for v in self.list_vars_int:
            self.list_name_integer_vars.append( v.get_name() )

        index = 0
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        name_func_to_search_for_deps = {}
        for func in self.reader.list_omc_functions:
            name_func_to_search_for_deps[func.get_name()] = func
        for var in self.reader.list_calculated_vars:
            self.dic_calc_var_index[var.get_name()] = index
            index += 1
        for var in self.reader.list_calculated_vars:
            expr = self.reader.dic_calculated_vars_values[var.get_name()]
            if type(expr)==list:
                for line in expr:
                    # A multi-output OMC function call (X = func(..., &Y, &Z, ...)) assigns several
                    # calculated vars from a single call: Y/Z are sibling outputs, not dependencies
                    # of X, even though their own "SHOULD NOT BE USED" marker appears on this line.
                    sibling_outputs = []
                    for func_name in name_func_to_search_for_deps:
                        if func_name + "(" in line or func_name + " (" in line:
                            sibling_outputs.extend(name_func_to_search_for_deps[func_name].find_outputs_from_call(line))
                    line_tmp = transform_line(line)
                    match = ptrn_calc_var.findall(line_tmp)
                    for name in match:
                        if name == var.get_name(): continue
                        if name in sibling_outputs: continue
                        if var.get_name() not in self.dic_calc_var_recursive_deps:
                            self.dic_calc_var_recursive_deps[var.get_name()] = []
                        if name not in self.dic_calc_var_recursive_deps[var.get_name()]:
                            self.dic_calc_var_recursive_deps [var.get_name()].append(name)

    ##
    # build the list of all elements
    # @param self : object pointer
    # @return
    def build_elements(self):
        # ----------------------------------------------------------------------------------
        # Building info for the generation of C ++ methods defineElements(...)
        # ----------------------------------------------------------------------------------
        ## everything is done on reading
        self.list_elements = self.reader.list_elements

    ##
    # Sort external function depending on where they are called:
    # If they are called in functionDAE => original call in a when equation => insert in setZOMC
    # If they are called in eqFunction => insert in setFOMC
    # Native functions such as omc_assert and omc_terminate are also concerned
    # @param self : object pointer
    # @return
    def build_call_functions(self):
        map_tags_num_eq = self.reader.get_map_tag_num_eq()
        list_omc_functions = self.reader.list_omc_functions
        name_func_to_search = {}
        for func in list_omc_functions:
            name_func_to_search[func.get_name()] = func

        # Analysis of MainC functions => if external call => will be added to setFOMC
        list_body_to_analyse = []
        list_body_to_append = []
        list_body_to_append_to_z = []

        for eq_mak in self.list_eq_maker_16dae:
            tag = find_value_in_map( map_tags_num_eq, eq_mak.get_num_omc() )
            if eq_mak.get_evaluated_var() == "" and tag == 'algorithm' and eq_mak.with_throw(): continue
            if (eq_mak.get_evaluated_var() == "" and tag != 'when') or (eq_mak.get_evaluated_var() != "" and tag == 'algorithm'):
                # call to a function and not evaluation of a variable
                body = eq_mak.get_body()
                body_tmp=[]
                for line in body:
                    if THREAD_DATA_OMC_PARAM in line:
                        line=line.replace(THREAD_DATA_OMC_PARAM, "")
                        body_tmp.append(line)
                    #removing of clean ifdef
                    elif HASHTAG_IFDEF not in line and HASHTAG_ENDIF not in line \
                            and "SIM_PROF_" not in line and "NORETCALL" not in line:
                        body_tmp.append(line)

                list_body_to_analyse.append(body_tmp)

        global_pattern_index = 0
        dic_var_name_to_temporary_name = {}
        tmp_var_to_declare = []

        ptrn_evaluated_var = re.compile(r'[ \(]*data->localData(?P<var>\S*)[ ]*\/\*(?P<varName>[ \w\$\.()\[\],]*)\*\/[ \)]* = [ ]*(?P<rhs>[^;]+);')
        ptrn_tmp_decl = re.compile(r'(?P<type>[\w\_]+)\s*tmp[0-9]+\s*;')
        # functions calling an external function ???
        for body in list_body_to_analyse:
            new_body = []
            is_discrete = False
            found = False
            use_temporary_var = False
            function_name = ""
            for line in body:
                for name in name_func_to_search:
                    ptrn_function = re.compile(r'[ \(]*data->localData(?P<var>\S*)[ ]*\/\*(?P<varName>[ \w\$\.()\[\],]*)\*\/[ \)]* = [ ]*'+name+r'[ ]*\((?P<rhs>[^;]+);')
                    ptrn_function_tmp = re.compile(r'[ ]*tmp[0-9]+[ ]* = [ ]*'+name+r'[ ]*\((?P<rhs>[^;]+);')
                    match = re.match(ptrn_function, line)
                    if match is not None:
                        variables_set_by_omc_function = self.find_variables_set_by_omc_function(line, name_func_to_search[name], None)
                        discrete_variables_set_by_omc_function = self.find_discrete_variables_set_by_omc_function(line, name_func_to_search[name])
                        function_name = name
                        ## Sanity check: cannot assign a value to both a continuous and a discrete variable
                        if len(discrete_variables_set_by_omc_function) > 0 and len(discrete_variables_set_by_omc_function) < len(variables_set_by_omc_function):
                            error_exit("    Error: Function " + name + " is used to assign a value to both continuous and discrete variables, which is forbidden.")

                        if len(discrete_variables_set_by_omc_function) > 0:
                            is_discrete = True
                        else:
                            (line, dic_var_name_to_temporary_name_tmp, global_pattern_index) = self.replace_var_names_by_temporary_and_build_dictionary(line, variables_set_by_omc_function, global_pattern_index)
                            dic_var_name_to_temporary_name.update(dic_var_name_to_temporary_name_tmp)
                        found = True
                    else:
                        match_tmp = re.match(ptrn_function_tmp, line)
                        if match_tmp is not None:
                            found = True
                            use_temporary_var = True
                if "omc_assert" in line or "omc_terminate" in line:
                    found = True
                match_eval = re.search(ptrn_tmp_decl, line)
                if match_eval is not None:
                    tmp_var_to_declare.append(line)
                else:
                    match_eval = re.search(ptrn_evaluated_var, line)
                    if use_temporary_var and match_eval is not None:
                        eq = EquationBasedOnExternalCall(
                                      function_name,
                                      [line], \
                                      name, \
                                      to_param_address(name), \
                                      [], \
                                      "external_call_"+str(self.nb_eq_dyn), \
                                      -1 )
                        eq.set_num_dyn(self.nb_eq_dyn)
                        self.nb_eq_dyn += 1
                        self.list_additional_equations_from_call_for_setf.append(eq)
                    else:
                        new_body.append(line)
            if found and is_discrete:
                list_body_to_append_to_z.append("{\n")
                list_body_to_append_to_z.append(body)
                list_body_to_append_to_z.append("}\n\n")
            elif found:
                list_body_to_append.append("{\n")
                list_body_to_append.append(new_body)
                list_body_to_append.append("}\n\n")

        if len(list_body_to_append) > 0:
            for name in dic_var_name_to_temporary_name.keys():
                test_param_address(name)
                self.list_call_for_setf.append("  double " + dic_var_name_to_temporary_name[name]+ " = " + to_param_address(name) + " /* " + name + "*/;\n")

            for tmp_var in tmp_var_to_declare:
                self.list_call_for_setf.append(tmp_var)
            # Add the functions concerned
            for body in list_body_to_append:
                self.list_call_for_setf.extend(body)

            for name in dic_var_name_to_temporary_name.keys():
                test_param_address(name)
                eq = EquationBasedOnExternalCall(
                              function_name,
                              [to_param_address(name) + " /* " + name + " */ = " + dic_var_name_to_temporary_name[name]+";"], \
                              name, \
                              to_param_address(name), \
                              [], \
                              "external_call_"+str(self.nb_eq_dyn), \
                              -1 )
                eq.set_num_dyn(self.nb_eq_dyn)
                self.nb_eq_dyn += 1
                self.list_additional_equations_from_call_for_setf.append(eq)


        global_pattern_index = 0
        # Function analysis, if tag when: external call
        for eq_mak in self.list_eq_maker_16dae:
            tag = find_value_in_map( map_tags_num_eq, eq_mak.get_num_omc() )
            # Do not dump again when equations, reinit equations and equations that assigns a discrete variable
            if (tag == 'when' and not eq_mak.get_is_modelica_reinit() and len(list(filter(lambda x,eq_mak=eq_mak: (x.get_name() == eq_mak.get_evaluated_var()),self.list_all_vars_discr+self.list_vars_int))) == 0):
                body = eq_mak.get_body()
                body_tmp = self.handle_body_for_discrete(body, name_func_to_search, global_pattern_index)

                if any(ext in " ".join(body_tmp) for ext in self.list_when_eq_to_filter):
                    continue
                if "infoStreamPrint" in " ".join(body_tmp):
                    # filter assert
                    continue
                self.list_call_for_setz.extend(body_tmp)

        for body in list_body_to_append_to_z:
            body_tmp = self.handle_body_for_discrete(body, name_func_to_search, global_pattern_index)
            self.list_call_for_setz.extend(body_tmp)

        self.check_classification_with_omc()

    ##
    # Check that the continuous variables and the residuals are the ones of OpenModelica: its symbolic Jacobian relies on
    # its own classification, it would be wrong, without any other symptom, if Dynawo used another one
    # @param self : object pointer
    # @return
    def check_classification_with_omc(self):
        # generateCalculatedVariables="false": the calculated variables are continuous variables on purpose
        if self.reader.disable_generate_calc_vars:
            return
        errors = []

        # rows of the Jacobian
        ptrn_var_name = re.compile(r'/\*\s*(?P<name>.*?)\s*(?:variable\s*)?\*/')
        for eq in self.list_additional_equations_from_call_for_setf:
            match = ptrn_var_name.search(" ".join(eq.get_body()))
            name = match.group('name') if match is not None else eq.get_evaluated_var()
            errors.append("variable " + name + ", computed by a function call, is a continuous variable for Dynawo "
                          "but a calculated variable for OpenModelica")
        nb_equations = self.nb_eq_dyn - len(self.list_additional_equations_from_call_for_setf)
        nb_residuals_omc = len(self.reader.residual_vars_to_address_map) - self.nb_fictitious_residuals
        if nb_equations != nb_residuals_omc:
            errors.append("Dynawo has " + str(nb_equations) + " equations, OpenModelica " + str(nb_residuals_omc) + " residuals")

        # columns of the Jacobian
        continuous_vars = set(var.get_name() for var in self.list_vars_syst)
        for name in sorted(self.reader.jacobian_seed_names - continuous_vars):
            errors.append("variable " + name + " is a continuous variable for OpenModelica but not for Dynawo")

        for error in errors:
            print_warning("Classification different from OpenModelica: " + error + ". The symbolic Jacobian is not valid.")

    def handle_body_for_discrete(self, body, name_func_to_search, global_pattern_index):
        list_bool_var_names = [item.get_name() for item in self.list_all_bool_items]
        body_tmp = []
        for line in body:
            ## When an integer is set by passing a reference to into a function parameter,
            ## need to use an intermediate modelica_integer var to set the double value on Dynawo side
            found = False
            for name in name_func_to_search:
                if name+"(" in line or name +" (" in line:
                    variables_to_replace = self.find_discrete_variables_set_by_omc_function(line, name_func_to_search[name])
                    dic_var_name_to_temporary_name = {}
                    (line, dic_var_name_to_temporary_name, global_pattern_index) = self.replace_var_names_by_temporary_and_build_dictionary(line, variables_to_replace, global_pattern_index)

                    for name in dic_var_name_to_temporary_name.keys():
                        test_param_address(name)
                        if "integerDoubleVars" in to_param_address(name):
                            body_tmp.append("  modelica_integer " + dic_var_name_to_temporary_name[name]+ " = (modelica_integer)" + to_param_address(name) + " /* " + name + "*/;\n")
                        elif name in list_bool_var_names:
                            body_tmp.append("  modelica_boolean " + dic_var_name_to_temporary_name[name]+ " = fromNativeBool(" + to_param_address(name) + " /* " + name + "*/);\n")
                        else:
                            body_tmp.append("  modelica_real " + dic_var_name_to_temporary_name[name]+ " = " + to_param_address(name) + " /* " + name + "*/;\n")

                    line = line.replace(THREAD_DATA_OMC_PARAM, "")
                    body_tmp.append(line)

                    for key in dic_var_name_to_temporary_name.keys():
                        body_tmp.append("  "+to_param_address(key) + " /* " + key + " DISCRETE */ = " + dic_var_name_to_temporary_name[key]+";\n")
                    found = True
            if not found:
                if THREAD_DATA_OMC_PARAM in line:
                    line = line.replace(THREAD_DATA_OMC_PARAM, "")
                    body_tmp.append(line)
                #removing of clean ifdef
                elif HASHTAG_IFDEF not in line and HASHTAG_ENDIF not in line \
                        and "SIM_PROF_" not in line and "NORETCALL" not in line:
                    body_tmp.append(line)
        return body_tmp

    def find_discrete_variables_set_by_omc_function(self, line_with_call, func):

        def filter_discrete_var(var_name):
            return "integerDoubleVars" in to_param_address(var_name) or "discreteVars" in to_param_address(var_name)

        return self.find_variables_set_by_omc_function(line_with_call, func, \
                lambda var_name: filter_discrete_var(var_name))

    def find_variables_set_by_omc_function(self, line_with_call, func, filter):
        outputs = func.find_outputs_from_call(line_with_call)
        variables_to_replace = []
        for var_name in outputs:
            if filter is None or filter(var_name):
                variables_to_replace.append(var_name)
        return variables_to_replace

    ##
    # Replace all variables by a temporary name
    # @param self: object pointer
    # @param line: line to analyse
    # @return line to use
    def replace_var_names_by_temporary_and_build_dictionary(self, line, variables_to_replace, global_pattern_index):
        ptrn_var = re.compile(r'data->localData\[(?P<localDataIdx>[0-9]+)\]->(?P<var>[\w\[\]]+)[ ]*\/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        ptrn_var_no_desc = re.compile(r'data->localData\[(?P<localDataIdx>[0-9]+)\]->(?P<var>[\w\[\]]+)[ ]*\/\* (?P<varName>[\w\$\.()\[\],]*) \*\/')
        match = ptrn_var.findall(line)
        map_to_replace = {}

        prefix_temporary_var = "external_call_tmp_"
        dic_var_name_to_temporary_name = {}
        for idx, add, name in match:
            if name not in variables_to_replace: continue
            replacement_string = "@@@" + str(global_pattern_index) + "@@@"
            line = line.replace("data->localData["+str(idx)+"]->"+add, replacement_string)
            map_to_replace[replacement_string] = prefix_temporary_var+str(global_pattern_index)
            dic_var_name_to_temporary_name[name] = map_to_replace[replacement_string]
            global_pattern_index +=1
        match = ptrn_var_no_desc.findall(line)
        for idx, add, name in match:
            if name not in variables_to_replace: continue
            replacement_string = "@@@" + str(global_pattern_index) + "@@@"
            line = line.replace("data->localData["+str(idx)+"]->"+add, replacement_string)
            map_to_replace[replacement_string] = prefix_temporary_var+str(global_pattern_index)
            dic_var_name_to_temporary_name[name] = map_to_replace[replacement_string]
            global_pattern_index +=1

        for pattern_to_replace in map_to_replace:
            line = line.replace(pattern_to_replace, map_to_replace[pattern_to_replace])
        return (line, dic_var_name_to_temporary_name, global_pattern_index)

##
    # Take the equations from *_16dae.c file found by the read and create eq maker object from them
    # @param self : object pointer
    # @return
    def collect_eq_makers_from_16_dae(self):
        # Recovery of the map [var name evaluated] --> [ Func / Eq number in *_info.xml]
        # In the "equations" section of *_info.xml, each equation defines the value
        # of a var with respect to other vars. The name of the evaluated var is in the attribut "defines".
        # We can thus associate the name of the evaluated var with the number of the equation which evaluates it.
        # This map is then used to determine, for each function of a C file, the name of the var it evaluates.
        # Warning:
        # The case of linear and nonlinear systems is particular concerning the determination
        # of the evaluated var considering that several equations must leave a function (see + far).
        map_num_eq_vars_defined = self.reader.get_map_num_eq_vars_defined()


        ##########################################################
        # Equations from main *.c file
        ##########################################################
        # List of equations from main *.c file
        list_eq_maker_16dae_c = []

        # Build the eqMaker for functions of the dae *.c file
        for f in self.reader.list_func_16dae_c:
            eq_maker = EqMaker(f)
            list_eq_maker_16dae_c.append( eq_maker )
        map_dep = self.reader.get_map_dep_vars_for_func()

        #retrieve the existing jacobian functions
        eval_var_name_to_jacobian_func = {}
        for f in self.reader.list_func_12jac_c:
            if not is_result_var_jacobian_func(f):
                continue
            eq_mak_num_omc = f.get_num_omc()
            name_var_eval = None

            # for Modelica reinit equations, the evaluated var scan does not always work
            # a fallback is to look at the variable defined in this case
            if eq_mak_num_omc in map_num_eq_vars_defined.keys():
                if len(map_num_eq_vars_defined[eq_mak_num_omc]) > 1:
                    error_exit("   Error: Found an equation (id: " + eq_mak_num_omc+") defining multiple variables. This is not supported in Dynawo.")
                name_var_eval = map_num_eq_vars_defined[eq_mak_num_omc] [0]
            if name_var_eval is not None:
                var_name = jacobian_name_to_variable_name(name_var_eval)
                eval_var_name_to_jacobian_func[var_name] = f


        # Find, for each function of the main *.c file :
        # - the variable it evaluates
        # - the vars on which it depends to evaluate this variable
        for eq_mak in list_eq_maker_16dae_c:
            eq_mak_num_omc = eq_mak.get_num_omc()
            name_var_eval = None

            # for Modelica reinit equations, the evaluated var scan does not always work
            # a fallback is to look at the variable defined in this case
            if eq_mak_num_omc in map_num_eq_vars_defined.keys():
                if len(map_num_eq_vars_defined[eq_mak_num_omc]) > 1:
                    error_exit("   Error: Found an equation (id: " + eq_mak_num_omc+") defining multiple variables. This is not supported in Dynawo.")
                name_var_eval = map_num_eq_vars_defined[eq_mak_num_omc] [0]

            if name_var_eval is not None and self.reader.is_fictitious_residual_vars(name_var_eval):
                continue

            list_depend = [] # list of vars on which depends the function
            if name_var_eval is not None:
                if len(list(filter(lambda x, name = name_var_eval : x.get_name() == name, self.list_vars_syst))) == 0 and \
                  len(list(filter(lambda x, name = name_var_eval+".re" : x.get_name() == name, self.list_vars_syst))) > 0 and \
                  len(list(filter(lambda x, name = name_var_eval+".im" : x.get_name() == name, self.list_vars_syst))) > 0:
                    eq_mak.set_complex_eq(True)
                eq_mak.set_evaluated_var(name_var_eval)
                list_depend.append(name_var_eval) # The / equation function depends on the var it evaluates
                if name_var_eval in map_dep.keys():
                    list_depend.extend( map_dep[name_var_eval] ) # We get the other vars (from *._info.xml)

                eq_mak.set_depend_vars(list_depend)
                eq_type = ALGEBRAIC
                if len(list(filter(lambda x, name = name_var_eval : x.get_name() == name, self.list_vars_der))) > 0:
                    eq_type = DIFFERENTIAL
                elif name_var_eval in self.reader.var_name_to_eq_type:
                    eq_type = self.reader.var_name_to_eq_type[name_var_eval]
                eq_mak.set_type( eq_type )

                if name_var_eval in eval_var_name_to_jacobian_func:
                    eq_mak.set_body_for_jacobian(eval_var_name_to_jacobian_func[name_var_eval].get_body())


        # Build an equation for each function in the dae *.c file
        ptrn_dummy_ext_var_call = re.compile(r'\bomc_dummy[0-9]+\s*\(')
        for eq_mak in list_eq_maker_16dae_c:
            if any(ptrn_dummy_ext_var_call.search(line) for line in eq_mak.get_raw_body()):
                # This equation only exists to keep OMC from treating an external variable as
                # trivially constant/removable (see scriptVarExt.py's dummy1/dummy2/... calls);
                # it carries no real physics and must not appear in the generated dynamic model.
                self.nb_fictitious_residuals += 1
                continue
            eq_mak.prepare_body_for_equation()
            self.list_all_equations.append( eq_mak.create_equation() )
            self.list_eq_maker_16dae.append(eq_mak)
    ##
    # collect the equations defining the model and assigns them an unique id
    # @param self : object pointer
    # @return
    def collect_eq_syst(self):
        ##########################################################

        # ---------------------------------------------------------------------
        # The equations of the system to solve (in DYNAWO)
        # ---------------------------------------------------------------------
        # We recover the equations which will be used to constitute the system to be solved
         # ... We concatene the vars syst (state + alg) and the vars der (state),
        # and we recover the equations associated with these vars, that is to say
        # the equations that evaluate these vars.
        for var_name in self.reader.auxiliary_var_to_keep:
            for eq in filter(lambda x: (not x.get_is_modelica_reinit()) and (x.get_evaluated_var() == var_name), self.list_all_equations):
                self.list_eq_syst.append(eq)

        list_residual_vars_for_sys_build = sorted(self.reader.residual_vars_to_address_map.keys())
        for var_name in list_residual_vars_for_sys_build:
            for eq in filter(lambda x: (not x.get_is_modelica_reinit()) and (x.get_evaluated_var() == var_name), self.list_all_equations):
                self.list_eq_syst.append(eq)

        list_vars_for_sys_build = itertools.chain(self.list_vars_syst, self.list_vars_der)
        for var in list_vars_for_sys_build:
            for eq in filter(lambda x: (not x.get_is_modelica_reinit()) and (x.get_evaluated_var() == var.get_name()), self.list_all_equations):
                self.list_eq_syst.append(eq)

        list_vars_for_sys_build = itertools.chain(self.list_vars_syst, self.list_vars_der)
        for var in list_vars_for_sys_build:
            for eq in filter(lambda x: (not x.get_is_modelica_reinit()) and (x.complex_eq) and \
                             (x.get_evaluated_var()+".re" == var.get_name()), self.list_all_equations):
                self.list_eq_syst.append(eq)

        for var_name in self.reader.dummy_der_variables:
            name = "der("+var_name.replace("_dummy_der","")+")"
            for eq in filter(lambda x: (not x.get_is_modelica_reinit()) and (x.get_evaluated_var() == name), self.list_all_equations):
                self.list_eq_syst.append(eq)


        #... Sort the previous functions with their index in the main *.c file (and other *.c)
        self.list_eq_syst.sort(key = cmp_to_key_dynawo(cmp_equations))

        # ... we give them a number for DYNAWO
        i = 0 # num dyn of the equation
        for eq in self.list_eq_syst:
            var_name = eq.get_evaluated_var()
            if var_name not in self.reader.fictive_continuous_vars_der and not self.reader.is_auxiliary_vars(var_name):
                eq.set_num_dyn(i)
                i += 1
                if eq.complex_eq:
                    i+=1 # save an index for the imaginary part of the evaluated complex
            else:
                eq.set_num_dyn (-1) # can detect bugs
        self.nb_eq_dyn = i

    ##
    # collect the equations due to Modelica reinit command and assigns them an unique id
    # @param self : object pointer
    # @return
    def collect_reinit_eq(self):
         # ---------------------------------------------------------------------
        # Equations due to Modelica reinit commands
        # ---------------------------------------------------------------------
        # We retrieve all equations due to Modelica reinit commands
        for var in self.list_vars_syst + self.list_all_vars_discr + self.list_vars_int:
            #retrieve the num_dyn attribute : retrieve the equation linked with the current variable
            num_dyn = None
            for eq_standard in filter(lambda x: (not x.get_is_modelica_reinit()) \
                                      and ((x.get_evaluated_var() == var.get_name()) or (x.get_evaluated_var() == 'der(' + var.get_name() + ')')), self.list_all_equations):
                num_dyn = eq_standard.get_num_dyn()
                break

            # retrieve all Modelica reinit equations linked with the current variable
            for eq in filter(lambda x: x.get_is_modelica_reinit() \
                             and ((x.get_evaluated_var() == var.get_name()) or (x.get_evaluated_var() == 'der(' + var.get_name() + ')')), self.list_eq_maker_16dae):
                eq_type = ALGEBRAIC
                if var in self.list_vars_der > 0:
                    eq_type = DIFFERENTIAL
                elif var.get_name() in self.reader.var_name_to_eq_type:
                    eq_type = self.reader.var_name_to_eq_type[var.get_name()]
                equation = Equation(eq.get_body(), eq.get_evaluated_var(), eq.get_depend_vars(), "", eq.get_num_omc(), eq_type)
                if (num_dyn is not None):
                    equation.set_num_dyn(num_dyn)

                if (var in self.list_vars_syst):
                    if var.get_name() not in self.map_eq_reinit_continuous:
                        self.map_eq_reinit_continuous [var.get_name()] = []
                    self.map_eq_reinit_continuous[var.get_name()].append(equation)
                elif (var in self.list_all_vars_discr + self.list_vars_int):
                    if (var.get_name()) not in self.map_eq_reinit_discrete:
                        self.map_eq_reinit_discrete [var.get_name()] = []
                    self.map_eq_reinit_discrete [var.get_name()].append(equation)
                else:
                    error_exit('bad Modelica reinit equation : ' + eq.get_body())

    ##
    # collect the integer equations
    # @param self : object pointer
    # @return
    def collect_int_eq(self):
        # List of function bodies evaluating integer vars
        list_func_bodies_int_names = {}

        for v in self.list_vars_int:
            for eq_mak in self.list_eq_maker_16dae:
                if (v.get_name() == eq_mak.get_evaluated_var()) and (not eq_mak.get_is_modelica_reinit()):
                    list_func_bodies_int_names[v.get_name()]= eq_mak.get_body()
                    break

        # add integer equations to setZ
        keys = list(list_func_bodies_int_names.keys())
        keys.sort()
        for key in keys:
            int_equation = INTEquation(key)
            int_equation.set_body(list_func_bodies_int_names[key])
            int_equation.prepare_body()
            self.list_int_equations.append(int_equation)

    ##
    # create root objects for all discrete variables
    # @param self : object pointer
    # @return
    def create_root_objects(self):
        # Creation of the rootObject list

        for v in self.list_vars_when :
            self.list_root_objects.append( RootObject(v.get_name()) )

        list_continuous_vars_and_params = []
        list_continuous_vars_and_params.extend(self.list_vars_syst)
        list_continuous_vars_and_params.extend(self.list_vars_der)
        list_continuous_vars_and_params.extend(self.list_params_real)

        # Get zero crossing function description
        filtered_func = list(self.zc_filter.get_function_zero_crossing_description_raw_func())
        filtered_func = filtered_func[1:-1] # remove last and first elements which are "}" and "{"
        index  = 0
        for line in filtered_func:
            result = re.search('\"(.*)\"', line)
            if result is not None:
                filtered_func[index] = result.group(1)
            index +=1

        map_equation = self.reader.get_map_equation_formula()
        for r_obj in self.list_root_objects:
            # For the current when variable, search for the body of the function
            # which evaluates the variable whenCondition (for, later, retrieve the number of relationship associated with the
            # var whenCondition)
            for eq_mak in self.list_eq_maker_16dae:
                if r_obj.get_when_var_name() == eq_mak.get_evaluated_var():
                    r_obj.set_body_for_num_relation( eq_mak.get_raw_body() )
                    if len(filtered_func) > 0:
                        eq = map_equation[eq_mak.get_num_omc()]
                        eq = eq.replace(r_obj.get_when_var_name() + " = ","").replace("(*","/*").replace("*)","*/")
                        r_obj.set_duplicated_in_zero_crossing(eq in filtered_func)
                    break
            r_obj.prepare_body()
    ##
    # collect the root equations
    # @param self : object pointer
    # @return
    def collect_root_eq(self):
        # List of function fields evaluating discrete vars
        list_func_bodies_discr = []
        list_func_bodies_discr_names = {}

        list_vars_for_sys_build = itertools.chain(self.list_vars_syst, self.list_vars_der)
        map_tags_num_eq = self.reader.get_map_tag_num_eq()
        for v in self.list_all_vars_discr:
            for eq_mak in self.list_eq_maker_16dae:
                if v.get_name() == eq_mak.get_evaluated_var():

                    ## SANITY CHECK: cannot assign a continuous value to a discrete real outside of a when or a if
                    if is_discrete_real_var(v):
                        for real_var in list_vars_for_sys_build:
                            for depend_var in filter(lambda x: x == real_var.get_name(), eq_mak.get_depend_vars()):
                                if map_tags_num_eq[eq_mak.get_num_omc()] != "when" and "if" not in str(eq_mak.get_body()):
                                    error_msg = "    Error: Found an equation (id:"+str(eq_mak.get_num_omc())+") that assigns the continuous variable " + depend_var+\
                                        " to the discrete real variable " + v.get_name() +\
                                        " outside of the scope of a when or a if. Please rewrite the equation or check that you didn't connect a zPin to a ImPin.\n"
                                    error_exit(error_msg)

                    list_func_bodies_discr.append( eq_mak.get_body() )
                    list_func_bodies_discr_names[v.get_name()]=eq_mak.get_body()
                    break

        i = 0
        self.nb_root_objects = 0
        self.list_when_eq_to_filter = []
        # we first assign a DYNAWO number to whenConditions not duplicated in the zero crossings functions (and thus that will be evaluated in G)
        for r_obj in self.list_root_objects:
            # we assign a DYNAWO number (from 0 -> nb vars whenCondition) to each variable whenCondition
            if not r_obj.get_duplicated_in_zero_crossing():
                r_obj.set_num_dyn(i)


            # For each RootObject (or each var whenCondition), we review the bodies
            # of function evaluating the discrete vars and we extract the pieces executed
            # when the whenCondition is checked.
            r_obj.filter_when_cond_blocks( list_func_bodies_discr )

            if re.search(r'relationhysteresis\(tmp[0-9]+, data->localData\[0\]->timeValue, 999999.0, tmp[0-9]+, tmp[0-9]+, [0-9]+, Greater\);',transform_rawbody_to_string(r_obj.get_body_for_num_relation())):
                r_obj.set_num_dyn(-1)
                self.list_when_eq_to_filter.append(str(r_obj.get_when_var_name())+" ")
                continue

            #r_obj.printWhenEquation()
            if not r_obj.get_duplicated_in_zero_crossing():
                self.nb_root_objects += 1
                i += 1

        # we then assign a DYNAWO number to the remaining whenConditions
        for r_obj in self.list_root_objects:
            if r_obj.get_duplicated_in_zero_crossing() and (str(r_obj.get_when_var_name())+" ") not in self.list_when_eq_to_filter:
                r_obj.set_num_dyn(i)
                i += 1

        # preparation of blocks for setZ
        keys = list(list_func_bodies_discr_names.keys())
        keys.sort()
        for key in keys:
            z_equation = ZEquation(key)
            z_equation.set_body(list_func_bodies_discr_names[key])
            z_equation.prepare_body()
            if any(ext in " ".join(z_equation.get_body()) for ext in self.list_when_eq_to_filter):
                continue
            self.list_z_equations.append(z_equation)

        # add Modelica reinit equations
        keys = list(self.get_map_eq_reinit_discrete().keys())
        keys.sort()
        for var_name in keys:
            eq_list = self.get_map_eq_reinit_discrete()[var_name]
            for eq in eq_list:
                z_equation = ZEquation("reinit for " + var_name)
                z_equation.set_body(eq.get_body_for_modelica_reinit_affectation())
                z_equation.prepare_body()
                if any(ext in " ".join(z_equation.get_body()) for ext in self.list_when_eq_to_filter):
                    continue
                self.list_z_equations.append(z_equation)

    ##
    # Take the equations found by the read and sort them
    # Change their expression and transforms them in residual function
    # @param self : object pointer
    # @return
    def build_equations(self):
        self.zc_filter.remove_fictitious_gequation()
        # ---------------------------------------------------------------------
        # The equations of the system to solve (in DYNAWO)
        # ---------------------------------------------------------------------
        self.collect_eq_makers_from_16_dae()
        self.collect_eq_syst()
         # ---------------------------------------------------------------------
        # Equations due to Modelica reinit commands
        # ---------------------------------------------------------------------
        self.collect_reinit_eq()

        # ---------------------------------------------------------------------
        # The equations that evaluate Boolean vars of type whenCondition
        # ---------------------------------------------------------------------
        #... These variables (boolean) are in the main *.c file when when
        #    are used in the *.mo.
        #    They are "true" if the associated condition is true, "false" otherwise.
        # To be able to build evalZ (setZomc) and evalG (setGomc),
        # you need to link a relationship number, a condition and the value of
        #    discret variables when this condition is met.
        # To do this, you must:
        # - Build a class containing these 3 elements and others:
        # + numRelation,
        # + expression of the condition
        # + concatenation of body parts (in the evaluating functions
        # the discrete vars) executes when the condition is checked
        # + a relationship number for DYNAWO. This num starts at 0 -> nb relations
        #    - Read in *_05evt every relation (not all are really useful)
        # and put the result in a dico: {numRelation: expr condition}
        # - Recover the eqMaker (not the equations, they do not include the
        # good info) functions evaluating whencondition
        # and, in the body of these functions, retrieve the relation number (4th arg
        # of relationhysteresis (...)).
        #      The list of whenCondition vars is already built above (in "build_variables()").
        # At this point, we know which relations concern whenCondition (we can forget the others)
        # and therefore knows the number of relationships to keep
        #    - With this, we can create objects of type "Relations"
        # - Then we recover the eqMaker (or eq?) Functions evaluating the discrete vars
        #      and we send their body in the good "Relations" objects
        #

        # Creation of the rootObject list
        self.create_root_objects()
        self.collect_root_eq()

        # List of function bodies evaluating integer vars
        self.collect_int_eq()

    ## Build the modes connected objects
    # @param self : object pointer
    def build_modes(self):
        self.build_relations()
        self.build_modes_discretes()

    ptrn_relationhysteresis_index = re.compile(
        r'relationhysteresis\(data, &tmp[0-9]+,.*?, (?P<index>[0-9]+), (?:Greater|Less|GreaterEq|LessEq)(?:, \w+)?\);')

    def find_relationhysteresis_indexes(self, text):
        return self.ptrn_relationhysteresis_index.findall(text)

    ##
    # Build the relations objects by parsing the existing equations
    # @param self : object pointer
    def build_relations(self):
        map_relations = {}
        # finding existing relations in system equations
        for eq in self.list_eq_syst:
            for index_relation in self.find_relationhysteresis_indexes(transform_rawbody_to_string(eq.get_raw_body())):
                eq_type = ALGEBRAIC
                if eq.get_type() == DIFFERENTIAL:
                    eq_type = DIFFERENTIAL
                elif eq.get_type() == MIXED:
                    eq_type = ALGEBRAIC
                assert(eq_type == ALGEBRAIC or eq_type == DIFFERENTIAL)
                map_relations[index_relation] = [eq_type, eq.get_src_fct_name()]

        for var, f in self.reader.list_complex_calculated_vars.items():
            raw_text = transform_rawbody_to_string(f.get_body())
            found_indexes = self.find_relationhysteresis_indexes(raw_text)
            for index_relation in found_indexes:
                if index_relation not in map_relations:
                    map_relations[index_relation] = [ALGEBRAIC, f.get_name()]
                elif map_relations[index_relation][0] == DIFFERENTIAL:
                    # this relation is also read by a calculated variable's own formula, which
                    # needs a fresh recomputation whenever it changes: upgrade its type to
                    # ALGEBRAIC (keeping its original owning equation) so a mode change on it
                    # triggers a full restoration (rotateBuffers + KINSOL resolve) instead of
                    # being skipped as a "cheap" differential-only mode change
                    map_relations[index_relation][0] = ALGEBRAIC

        # bulding relations objects
        content_to_analyze = transform_rawbody_to_string(self.reader.function_update_relations_raw_func.get_body()).split("else")[0];
        relations_found = re.findall(r'  data->simulationInfo->relations.*?= tmp[0-9]+;', content_to_analyze)
        self.nb_existing_relations = len(relations_found)
        if len(map_relations) > 0:
            self.nb_existing_relations = max(self.nb_existing_relations, max(int(idx) for idx in map_relations) + 1)
        # Some relationhysteresis calls live in equations that are neither part of list_eq_syst
        # (e.g. equations only computing a $whenCondition helper variable, never solved as part
        # of the system) nor exposed as a calculated var. They still consume a native relation
        # index in the OMC-generated code, so we must include them when computing the first free
        # index, otherwise a synthetic relation we create can collide with one of these.
        all_native_relation_indexes = set(int(idx) for idx in map_relations)
        for eq in self.list_all_equations:
            raw_body = eq.get_raw_body()
            if not any("relationhysteresis" in line for line in raw_body):
                continue
            for index_relation in self.find_relationhysteresis_indexes(transform_rawbody_to_string(raw_body)):
                all_native_relation_indexes.add(int(index_relation))
        if len(all_native_relation_indexes) > 0:
            self.nb_existing_relations = max(self.nb_existing_relations, max(all_native_relation_indexes) + 1)
        content_to_analyze = list(self.zc_filter.get_function_zero_crossings_raw_func())
        gout_assignements = []
        gout_relations = []
        tmps_definition = []
        tmps_to_add = []
        tmps_assignment = []
        ptrn_gout_assignement = re.compile(r'[\s]*gout\[[0-9]+\] = [a-zA-Z]*.*?\;')
        ptrn_tmps_definition = re.compile(r'modelica_[a-z]+ tmp[0-9]+?;')
        ptrn_tmps_used = re.compile(r'tmp(?P<index>[0-9]+)')
        ptrn_relation = re.compile(r'data->simulationInfo->storedRelations\[(?P<index>[0-9]+)\].*;')
        accumulate = []
        accumulate_relation = []
        for line in content_to_analyze:
            if line.strip() == "{" or len(line.strip()) == 0:
                continue
            if ptrn_tmps_definition.search(line) is not None:
                tmps_definition.append(strip_leading_closing_brace(line))
                continue
            if ptrn_gout_assignement.search(line) is not None:
                accumulate.append(line)
                gout_assignements.append(accumulate)
                gout_relations.append(accumulate_relation)
                accumulate = []
                accumulate_relation = []
                continue
            for match in re.findall(ptrn_relation, line):
                accumulate_relation.append(match)
            accumulate.append(line)
        index = 0
        relations_already_handled = []
        for relations_table in gout_relations:
            relations = []
            for relation in relations_table:
                if relation in map_relations and relation  not in relations_already_handled:
                    relations.append(relation)
                    relations_already_handled.append(relation)
            if len(relations) > 0:
                index_relation = relations[0]
                for relation in relations:
                    self.omc_relation_index_2_dynawo_relations_index[relation] = index_relation
                eq = ""
                for line in gout_assignements[index]:
                    if ptrn_gout_assignement.search(line) is not None:
                        eq = "  data->simulationInfo->relations[TO_REPLACE] = " + "=".join(line.split("=")[1:]).split("?")[0] +";\n"
                    elif re.search(r'tmp[0-9]+ = [a-zA-Z]*.*?\;', line) is not None:
                        for relation in relations:
                            line = line.replace("data->simulationInfo->storedRelations["+relation+"]","data->simulationInfo->storedRelations["+index_relation+"]")
                        tmps_assignment.append(strip_leading_closing_brace(line))
                        for match in re.findall(ptrn_tmps_used, line):
                            if "tmp"+match not in tmps_to_add:
                                tmps_to_add.append("tmp"+match)
                    else :
                        continue
                relation_to_add = Relation(index_relation, map_relations[index_relation][0])
                for index2 in range(1,len(map_relations[index_relation])):
                    relation_to_add.add_eq(map_relations[index_relation][index2])
                relation_to_add.set_body_definition(replace_var_names(eq.replace("TO_REPLACE", str(index_relation))))
                self.modes.add_relation(relation_to_add)

            index+=1
        self.add_tmps_for_modes(tmps_to_add, tmps_assignment, tmps_definition, False)

        if self.create_additional_relations():
            # finding hidden relations in system equations and create them
            tmps_assignment = []
            tmps_definition = []
            tmps_to_add = []
            index_additional_relation = 0
            for eq in self.list_eq_syst:

                no_event_nodes = []
                if eq.get_evaluated_var() in self.reader.var_name_to_mixed_residual_vars_types:
                    no_event_nodes = self.reader.var_name_to_mixed_residual_vars_types[eq.get_evaluated_var()].get_no_event()

                index_if = 0
                for line in eq.get_body():
                    if (re.search(r'modelica_[a-z]+ tmp[0-9]+?;', line)):
                        tmps_definition.append(strip_leading_closing_brace(line).replace("  ", ""))
                    if (re.search(r'tmp[0-9]+ = [a-zA-Z]*.*?\;', line)):
                        tmps_assignment.append(strip_leading_closing_brace(line).replace("  ", ""))
                    if (("Greater" in line or "Less" in line) and "relationhysteresis" not in line  and not no_event_nodes[index_if]):
                        tmps_relation = find_all_temporary_variable_in_line(line)
                        for tmp in tmps_relation:
                            tmps_to_add.extend(add_tmp_update_relations(tmp, tmps_assignment, tmps_to_add))
                        index_relation_to_create = index_additional_relation + self.nb_existing_relations
                        index_additional_relation += 1
                        eq_type = eq.get_type()
                        relation_to_create = Relation(index_relation_to_create, eq_type)
                        relation_to_create.set_condition(line)
                        relation_to_create.add_eq(eq.get_src_fct_name())
                        relation_to_create.set_body_definition("  data->simulationInfo->relations[" + str(index_relation_to_create) + "] = " + line.split(" = ")[0].replace("tmp", "tmp_cr").replace("  ", "") + ";\n")
                        self.modes.add_created_relation(relation_to_create)
                        self.nb_created_relations = index_additional_relation
                    if "else" in line:
                        index_if +=1
                    if "fmin" in line:
                        index_if +=1
                    if "fmax" in line:
                        index_if +=1

            for var, f in self.reader.list_complex_calculated_vars.items():
                var_name = var.get_name()
                no_event_nodes = []
                if var_name in self.reader.var_name_to_mixed_residual_vars_types:
                    no_event_nodes = self.reader.var_name_to_mixed_residual_vars_types[var_name].get_no_event()

                index_if = 0
                for line in f.get_body():
                    if (re.search(r'modelica_[a-z]+ tmp[0-9]+?;', line)):
                        tmps_definition.append(strip_leading_closing_brace(line).replace("  ", ""))
                    if (re.search(r'tmp[0-9]+ = [a-zA-Z]*.*?\;', line)):
                        tmps_assignment.append(strip_leading_closing_brace(line).replace("  ", ""))
                    if (("Greater" in line or "Less" in line) and "relationhysteresis" not in line) and index_if >= len(no_event_nodes):
                        error_exit("Could not determine whether the branch at index " + str(index_if) + " of calculated variable "
                            + var_name + " is a noEvent() node (no_event_nodes has " + str(len(no_event_nodes)) + " entries): " + line.strip())
                    if (("Greater" in line or "Less" in line) and "relationhysteresis" not in line  and not no_event_nodes[index_if]):
                        tmps_relation = find_all_temporary_variable_in_line(line)
                        for tmp in tmps_relation:
                            tmps_to_add.extend(add_tmp_update_relations(tmp, tmps_assignment, tmps_to_add))
                        index_relation_to_create = index_additional_relation + self.nb_existing_relations
                        index_additional_relation += 1
                        relation_to_create = Relation(index_relation_to_create, ALGEBRAIC)
                        relation_to_create.set_condition(line)
                        relation_to_create.add_eq(f.get_name())
                        relation_to_create.set_body_definition("  data->simulationInfo->relations[" + str(index_relation_to_create) + "] = " + line.split(" = ")[0].replace("tmp", "tmp_cr").replace("  ", "") + ";\n")
                        self.modes.add_created_relation(relation_to_create)
                        self.nb_created_relations = index_additional_relation
                    if "else" in line:
                        index_if +=1
                    if "fmin" in line:
                        index_if +=1
                    if "fmax" in line:
                        index_if +=1

            self.add_tmps_for_modes(tmps_to_add, tmps_assignment, tmps_definition, True)

    ##
    # Add tmps definitions and assignments
    # @param self : object pointer
    # @param tmps_to_add : list of tmps to consider
    # @param tmps_assignment : list of tmps assignment to consider
    # @param tmps_definition : list of tmps definitions to consider
    # @param created_relation_tmp : indicates if the tmp is a tmp related to created_relation
    def add_tmps_for_modes(self, tmps_to_add, tmps_assignment, tmps_definition, created_relation_tmp):
        for tmp_to_add in tmps_to_add:
            for tmp_definition in tmps_definition:
                if find_all_temporary_variable_in_line(tmp_definition)[0] == tmp_to_add:
                    if created_relation_tmp:
                        tmp_definition = tmp_definition.replace("tmp", "tmp_cr")
                        self.modes.add_to_body_for_tmps_created_relations("  " + tmp_definition)
                    else:
                        tmp_definition = tmp_definition + "\n"
                        self.modes.add_to_body_for_tmps("  " + tmp_definition)
        # Keep the original order of the assignments so that each tmp is computed after the tmps it depends on
        for tmp_assignment in tmps_assignment:
            if find_all_temporary_variable_in_line(tmp_assignment)[0] in tmps_to_add:
                if created_relation_tmp:
                    tmp_assignment = replace_var_names(tmp_assignment).replace("tmp", "tmp_cr")
                    self.modes.add_to_body_for_tmps_created_relations("  " + tmp_assignment)
                else:
                    tmp_assignment = replace_var_names(tmp_assignment) + "\n"
                    self.modes.add_to_body_for_tmps("  " + tmp_assignment)

    ##
    # Build the modes_z and modes_bool map by using the dependencies between variables
    # @param self : object pointer
    def build_modes_discretes(self):
        for eq in self.list_eq_syst:
            for var in eq.get_depend_vars():
                if (var in self.list_name_discrete_vars or var in self.list_name_integer_vars):
                    boolean = False
                    for var_bool in self.list_vars_bool:
                        if var_bool.name == var:
                            boolean = True
                    evaluated_var = eq.get_evaluated_var()
                    if (eq.get_type() == DIFFERENTIAL or eq.get_type() == MIXED):
                        if (var not in self.modes.modes_discretes):
                            self.modes.modes_discretes[var] = ModeDiscrete(eq.get_type(), boolean)
                    elif (evaluated_var not in self.list_name_discrete_vars and evaluated_var not in self.list_name_integer_vars):
                        if (var not in self.modes.modes_discretes):
                            self.modes.modes_discretes[var] = ModeDiscrete(eq.get_type(), boolean)
                        else:
                            self.modes.modes_discretes[var].set_type(eq.get_type())
                    else:
                        continue
                    self.modes.modes_discretes[var].add_eq(eq.get_src_fct_name())

        for calc_var, f in self.reader.list_complex_calculated_vars.items():
            raw_text = transform_rawbody_to_string(f.get_body())
            for var in self.list_name_discrete_vars + self.list_name_integer_vars:
                if not re.search(r'\b' + re.escape(var) + r'\b', raw_text):
                    continue
                boolean = False
                for var_bool in self.list_vars_bool:
                    if var_bool.name == var:
                        boolean = True
                if (var not in self.modes.modes_discretes):
                    self.modes.modes_discretes[var] = ModeDiscrete(ALGEBRAIC, boolean)
                else:
                    self.modes.modes_discretes[var].set_type(ALGEBRAIC)
                self.modes.modes_discretes[var].add_eq(f.get_name())

        for eq in self.list_int_equations:
            relations_found = re.findall(r'relationhysteresis\(tmp[0-9]+, .*?, .*?, .*?, [0-9]+, .*?\);', transform_rawbody_to_string(eq.get_body()))
            for _ in relations_found:
                self.modes.modes_discretes[eq.get_name()] = ModeDiscrete(ALGEBRAIC, False)

        for var in self.reader.list_calculated_vars :
            if var.get_alias_name() != "":
                if (var.get_name() not in self.modes.modes_discretes):
                    self.modes.modes_discretes[var.get_alias_name()] = ModeDiscrete(ALGEBRAIC, False)
                else:
                    self.modes.modes_discretes[var.get_alias_name()].set_type(ALGEBRAIC)


    ##
    # Change the expression of warnings and assert in order to add them to evalF
    # @param self : object pointer
    # @return
    def build_warnings(self):
        # omc_assert
        warnings = self.reader.warnings
        for warning in warnings:
            warning = Warn(warning)
            warning.prepare_body()
            do_it = True
            for line in warning.get_body_for_setf():
                if "SHOULD NOT BE USED" in line:
                    do_it = False
                    break
            if do_it:
                self.list_warnings.append(warning)
        map_tags_num_eq = self.reader.get_map_tag_num_eq()
        for eq in self.list_all_equations:
            tag = find_value_in_map( map_tags_num_eq, eq.get_num_omc() )
            if eq.get_evaluated_var() == "" and tag == 'algorithm' and eq.with_throw():
                warning = Warn(eq.get_body())
                warning.prepare_body()
                do_it = True
                for line in warning.get_body_for_setf():
                    if "SHOULD NOT BE USED" in line:
                        do_it = False
                        break
                if do_it:
                    self.list_warnings.append(warning)


    ##
    # prepare the equations/variables for setY0 methods
    # @param self : object pointer
    # @return
    def prepare_for_sety0(self):
        # In addition to system vars, discrete vars (bool or not) must be initialized as well
        # We concatenate system vars and discrete vars
        list_vars = itertools.chain(self.list_vars_syst, self.list_all_vars_discr, self.list_vars_int, self.reader.list_complex_const_vars)
        found_init_by_param_and_at_least2lines = False # for reading comfort when printing

        # sort by taking init function number read in *06inz.c
        list_vars = sorted(list_vars,key = cmp_to_key_dynawo(cmp_num_init_vars))
        calc_var_2_index = {}
        index=0
        for var in self.reader.list_calculated_vars:
            calc_var_2_index[var.get_name()] = index
            index += 1
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR[ ]*\/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        # We prepare the results to print in setY0omc
        for var in list_vars :
            if var.is_alias() and  (to_param_address(var.get_name()).startswith("SHOULD NOT BE USED")): continue
            if var in self.reader.list_complex_calculated_vars: continue
            if var.get_use_start() and (var.get_init_by_param_in_06inz() and var.should_use_default_start(self.reader.list_omc_functions)):
                 init_val = var.get_start_text()[0]
                 if init_val == "":
                     init_val = "0.0"
                 test_param_address(var.get_name())
                 line = self.assignment_format % ( to_param_address(var.get_name()) + " /* " + var.get_name() + " */" , init_val )
                 line = replace_var_names(line)
                 self.list_for_sety0.append(line)
            elif var.get_init_by_param (): # If the var was initialized with a param (not with an actual value)
                var.clean_start_text () # Clean up initialization text before printing

                # Lines for reading comfort at the impression
                if len(var.get_start_text()) > 1 :
                    if not found_init_by_param_and_at_least2lines:
                        self.list_for_sety0.append("\n")
                    found_init_by_param_and_at_least2lines = True
                else : found_init_by_param_and_at_least2lines = False

                for L in var.get_start_text() :
                    if "FILE_INFO" not in L and "omc_assert_warning" not in L:
                        L = replace_var_names(L)
                        L = self.string_constants_to_c_str(L)
                        self.list_for_sety0.append("  " + L)

                if len(var.get_start_text()) > 1 : self.list_for_sety0.append("\n") # reading comfort

            elif var.get_init_by_param_in_06inz():
                var.clean_start_text_06inz()
                # Lines for reading comfort at the impression
                if len(var.get_start_text_06inz()) > 1 :
                    if not found_init_by_param_and_at_least2lines:
                        self.list_for_sety0.append("\n")
                    found_init_by_param_and_at_least2lines = True
                else : found_init_by_param_and_at_least2lines = False

                self.list_for_sety0.append("  {\n")
                for L in var.get_start_text_06inz() :
                    if "FILE_INFO" not in L and "omc_assert_warning" not in L:
                        L = replace_var_names(L)

                        match = ptrn_calc_var.findall(L)
                        for name in match:
                            L = L.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                    "evalCalculatedVarI(" + str(calc_var_2_index[name]) + ") /* " + name)
                        self.list_for_sety0.append("  " + L)
                self.list_for_sety0.append("  }\n")

                if len(var.get_start_text_06inz()) > 1 : self.list_for_sety0.append("\n") # reading comfort
            elif is_const_var(var) and var.is_alias():
                test_param_address(var.get_name())
                alias_name = var.get_alias_name()
                test_param_address(alias_name)
                negated = "-" if var.get_alias_negated() else ""
                line = self.assignment_format % ( to_param_address(var.get_name()) + " /* " + var.get_name() + " */" , negated + to_param_address(alias_name) + " /* " + alias_name + " */" )
                line = replace_var_names(line)
                self.list_for_sety0.append(line)
            else:
                init_val = var.get_start_text()[0]
                if init_val == "":
                    init_val = "0.0"
                test_param_address(var.get_name())
                line = self.assignment_format % ( to_param_address(var.get_name()) + " /* " + var.get_name() + " */" , init_val )
                line = replace_var_names(line)
                self.list_for_sety0.append(line)

                # for reading comfort when printing
                found_init_by_param_and_at_least2lines = False

        # convert native boolean variables
        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_sety0)
    ##
    # return the list of lines that constitues the body of setY0
    # @param self : object pointer
    # @return list of lines
    def get_list_for_sety0(self):
        for line in self.list_for_sety0:
            if "omc_Modelica_Math_atan3" in line:
                index = self.list_for_sety0.index(line)
                line_tmp = transform_atan3_operator(line)
                self.list_for_sety0.pop(index)
                self.list_for_sety0.insert(index,line_tmp)
        return self.list_for_sety0

    ##
    # String constants (_OMC_LIT) are declared as std::string: convert them to const char* (modelica_string)
    # @param self : object pointer
    # @param line : line to transform
    # @return the transformed line
    def string_constants_to_c_str(self, line):
        for const_string in self.reader.list_of_stringconstants:
            if const_string+"," in line:
                line = line.replace(const_string+",", const_string+".c_str(),")
            elif const_string+";" in line:
                line = line.replace(const_string+";", const_string+".c_str();")
            elif const_string+" " in line:
                line = line.replace(const_string+" ", const_string+".c_str() ")
        return line


    ##
    # prepare the equations/variables for setY0 methods
    # @param self : object pointer
    # @return
    def prepare_for_callcustomparametersconstructors(self):
        found_init_by_param_and_at_least2lines = False # for reading comfort when printing
        # Initialization of external objects
        for var in self.reader.external_objects :
            var.clean_start_text () # Clean up initialization text before printing

            # Lines for reading comfort at the impression
            if len(var.get_start_text()) > 1 :
                if not found_init_by_param_and_at_least2lines:
                    self.list_for_callcustomparametersconstructors.append("\n")
                found_init_by_param_and_at_least2lines = True
            else : found_init_by_param_and_at_least2lines = False

            for L in var.get_start_text() :
                if "FILE_INFO" not in L and "omc_assert_warning" not in L:
                    L = replace_var_names(L)
                    L = self.string_constants_to_c_str(L)
                    self.list_for_callcustomparametersconstructors.append("  " + L)

            if len(var.get_start_text()) > 1 : self.list_for_callcustomparametersconstructors.append("\n") # reading comfort

        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_callcustomparametersconstructors)

    ##
    # return the list of lines that constitutes the body of callCustomParametersConstructors
    # @param self : object pointer
    # @return list of lines
    def get_list_for_callcustomparametersconstructors(self):
        if (len(self.reader.list_delay_defs) > 0):
            self.list_for_callcustomparametersconstructors.append("  // Delays\n")

        calc_var_2_index = {}
        for index, var in enumerate(self.reader.list_calculated_vars):
            calc_var_2_index[var.get_name()] = index

        for item in self.reader.list_delay_defs:
            test_param_address(item["name"])
            if "delayMaxName" in item:
                item["delayMax"] = to_param_address(item["delayMaxName"])
            address = to_param_address(item["name"])
            if address.startswith("SHOULD NOT BE USED - CALCULATED VAR"):
                calc_index = calc_var_2_index[item["name"]]
                # A calculated variable has no stable memory address of its own to point a Delay at
                # (unlike a state variable's slot in data->localData[0]->realVars). Point it at the
                # calculated variables cache instead, which is stable for the model's lifetime;
                # Delay only stores this pointer at construction and dereferences it later (once the
                # cache has actually been populated), so no eager evaluation is needed here.
                line_tmp = "  createDelay(" + item["exprId"] + \
                ", &(data->localData[0]->timeValue)" + \
                ", getCalculatedVarAddress((this)->getModelManager(), " + str(calc_index) + ")" + \
                ", " + item["delayMax"] + ");\n"
            else:
                line_tmp = "  createDelay(" + item["exprId"] + \
                ", &(data->localData[0]->timeValue)" + \
                ", &(" + address + ")" + \
                ", " + item["delayMax"] + ");\n"
            self.list_for_callcustomparametersconstructors.append(line_tmp)

        return self.list_for_callcustomparametersconstructors

    def filter_external_function_call(self):
        body = []
        if len(self.list_call_for_setf) > 0:
            for line in self.list_call_for_setf:
                if line.startswith("  {") or line.startswith("  }") : continue
                line = mmc_strings_len1(line)
                line = throw_stream_indexes(line)
                line = replace_var_names(line)
                if "MMC_DEFSTRINGLIT" in line:
                    line = line.replace("static const MMC_DEFSTRINGLIT(","")
                    line = line.replace(");","")
                    words = line.split(",")
                    name_var = words[0]
                    nb_words = len(words)
                    value =""
                    for i in range(2,nb_words):
                        value = value + words[i]
                    value = value.replace("\n","")
                    line_tmp = "  const modelica_string "+str(name_var)+" = "+str(value)+";\n"
                    body.append(line_tmp)
                elif "MMC_REFSTRINGLIT" in line:
                    line = line.replace("MMC_REFSTRINGLIT","")
                    body.append(line)
                elif OMC_METATYPE_TMPMETA in line:
                    body.append(replace_modelica_strings(line))
                elif ("TRACE_PUSH" not in line) and ("TRACE_POP" not in line) and ("const int equationIndexes[2]" not in line):
                    body.append(line)
            body.append("\n\n")
        return body

    ##
    # dump an equation into Fomc body
    # @param self : object pointer
    # @return
    def dump_eq(self, eq):
        map_eq_reinit_continuous = self.get_map_eq_reinit_continuous()
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        index = 0
        calc_var_2_index = {}
        for var in self.reader.list_calculated_vars:
            calc_var_2_index[var.get_name()] = index
            index += 1
        var_name = eq.get_evaluated_var()
        var_name_without_der = var_name [4 : -1] if 'der(' == var_name [ : 4] else var_name
        if var_name not in self.reader.fictive_continuous_vars_der:
            standard_eq_body = []
            eq_body = []
            standard_eq_body.append (self.ptrn_f_name %(eq.get_src_fct_name()))
            for line in eq.get_body_for_setf():
                match = ptrn_calc_var.findall(line)
                for name in match:
                    line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                            "evalCalculatedVarI(" + str(calc_var_2_index[name]) + ") /* " + name)
                eq_body.append(line)

            no_event_nodes = []
            if var_name in self.reader.var_name_to_mixed_residual_vars_types:
                no_event_nodes = self.reader.var_name_to_mixed_residual_vars_types[var_name].get_no_event()

            index_if = 0
            if self.create_additional_relations():
                index = 0
                index_relation = 0
                for line in eq_body:
                    if (("Greater" in line or "Less" in line) and "relationhysteresis" not in line and not no_event_nodes[index_if]):
                        index_relations = self.modes.find_index_relation(eq.get_src_fct_name())
                        assert(len(index_relations) > 0 and index_relation < len(index_relations))
                        eq_body[index] = self.transform_in_relation(line, index_relations[index_relation])
                        index_relation += 1
                    if "else" in line:
                        index_if +=1
                    if "fmin" in line:
                        index_if +=1
                    if "fmax" in line:
                        index_if +=1
                    index += 1
            standard_eq_body.extend(eq_body)

            if self.keep_continous_modelica_reinit() and ((var_name in map_eq_reinit_continuous) or (var_name_without_der in map_eq_reinit_continuous)):
                var_name_modelica_reinit = var_name if var_name in map_eq_reinit_continuous else var_name_without_der
                eq_list = map_eq_reinit_continuous [var_name_modelica_reinit]
                first_eq = True
                self.list_for_setf.append("  //reinit equations for " + var_name_modelica_reinit + "\n")
                for eq in eq_list:
                    if (not first_eq):
                        self.list_for_setf.append("  else ")
                    self.list_for_setf.extend(eq.get_body_for_setf())
                    self.list_for_setf.extend("\n")
                    first_eq = False
                self.list_for_setf.append("  else \n")
                self.list_for_setf.append("  {\n")
                self.list_for_setf.extend(standard_eq_body)
                self.list_for_setf.append("  }")
            else:
                self.list_for_setf.append("  {\n")
                self.list_for_setf.extend(standard_eq_body)
                self.list_for_setf.append("\n  }\n")
            self.list_for_setf.append("\n\n")
    ##
    # dump the lines of the system equation in the body of setF
    # @param self : object pointer
    # @return
    def dump_eq_syst_in_setf(self):
        algebraic_eq = []
        differential_eq = []
        mixed_eq = []
        for eq in self.get_list_eq_syst():
            if eq.get_type() == DIFFERENTIAL:
                differential_eq.append(eq)
            elif eq.get_type() == ALGEBRAIC:
                algebraic_eq.append(eq)
            else:
                mixed_eq.append(eq)
        if len(algebraic_eq) > 0:
            self.list_for_setf.append("  if (type != DIFFERENTIAL_EQ) {\n")
            for eq in algebraic_eq:
                self.dump_eq(eq)
            self.list_for_setf.append("  }\n")
        if len(differential_eq) > 0:
            self.list_for_setf.append("  if (type != ALGEBRAIC_EQ) {\n")
            for eq in differential_eq:
                self.dump_eq(eq)
            self.list_for_setf.append("  }\n")
        if len(mixed_eq) > 0:
            for eq in mixed_eq:
                self.dump_eq(eq)

    ##
    # dump the lines of the warning in the body of checkDataCoherence
    # @param self : object pointer
    # @return
    def dump_warnings_in_checkdatacoherence(self):
        for warn in self.list_warnings:
            if any("solve_nonlinear_system(" in line for line in warn.get_body_for_setf()):
                continue
            if warn.get_is_parameter_warning():
                self.list_for_parameters_warnings.append("{\n")
                self.list_for_parameters_warnings.extend(warn.get_body_for_setf())
                self.list_for_parameters_warnings.append("\n\n")
                self.list_for_parameters_warnings.append("}\n")
            else:
                self.list_for_warnings.append("{\n")
                self.list_for_warnings.extend(warn.get_body_for_setf())
                self.list_for_warnings.append("\n\n")
                self.list_for_warnings.append("}\n")
        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_parameters_warnings)
        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_warnings)

    ##
    # dump the lines of the warning in the body of setF
    # @param self : object pointer
    # @return
    def dump_external_calls_in_setf(self):
        if len(self.list_call_for_setf) > 0:
            self.list_for_setf.append("  // -------------- call functions ----------\n")
            # the inputs of the call may be calculated variables (e.g. a record built from them)
            ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
            calc_var_2_index = {var.get_name(): index for index, var in enumerate(self.reader.list_calculated_vars)}
            for line in self.filter_external_function_call():
                for name in ptrn_calc_var.findall(line):
                    line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                            "evalCalculatedVarI(" + str(calc_var_2_index[name]) + ") /* " + name)
                self.list_for_setf.append(line)


            algebraic_eq = []
            differential_eq = []
            mixed_eq = []
            for eq in self.list_additional_equations_from_call_for_setf:
                if eq.get_type() == DIFFERENTIAL:
                    differential_eq.append(eq)
                elif eq.get_type() == ALGEBRAIC:
                    algebraic_eq.append(eq)
                else:
                    mixed_eq.append(eq)
            if len(algebraic_eq) > 0:
                self.list_for_setf.append("  if (type != DIFFERENTIAL_EQ) {\n")
                for eq in algebraic_eq:
                    standard_eq_body = []
                    standard_eq_body.append (self.ptrn_f_name %(eq.get_src_fct_name()))
                    standard_eq_body.append ("  ")
                    standard_eq_body.extend(eq.get_body_for_setf())
                    standard_eq_body.append ("\n"  )
                    self.list_for_setf.extend(standard_eq_body)
                self.list_for_setf.append("  }\n")
            if len(differential_eq) > 0:
                self.list_for_setf.append("  if (type != ALGEBRAIC_EQ) {\n")
                for eq in differential_eq:
                    standard_eq_body = []
                    standard_eq_body.append (self.ptrn_f_name %(eq.get_src_fct_name()))
                    standard_eq_body.append ("  ")
                    standard_eq_body.extend(eq.get_body_for_setf())
                    standard_eq_body.append ("\n"  )
                    self.list_for_setf.extend(standard_eq_body)
                self.list_for_setf.append("  }\n")
            if len(mixed_eq) > 0:
                for eq in mixed_eq:
                    standard_eq_body = []
                    standard_eq_body.append (self.ptrn_f_name %(eq.get_src_fct_name()))
                    standard_eq_body.append ("  ")
                    standard_eq_body.extend(eq.get_body_for_setf())
                    standard_eq_body.append ("\n"  )
                    self.list_for_setf.extend(standard_eq_body)

            self.list_for_setf.append("\n\n")

    ##
    # prepare the lines that constitutes the body of setF
    # @param self : object pointer
    # @return
    def prepare_for_setf(self):
        self.dump_eq_syst_in_setf()
        self.dump_warnings_in_checkdatacoherence()
        self.dump_external_calls_in_setf()

        # convert native boolean variables
        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_setf)

        # remove atan3, replace pow by pow_dynawo
        for index, line in enumerate(self.list_for_setf):
            if "omc_Modelica_Math_atan3" in line:
                line = transform_atan3_operator(line)
            if "pow(" in line:
                line = replace_pow(line)
            line = replace_relation_indexes(line, self.omc_relation_index_2_dynawo_relations_index)
            self.list_for_setf [index] = line

    def transform_in_relation(self, line, index_relation):
        tmp_to_define = find_all_temporary_variable_in_line(line)[0]
        parenthesis_split = re.findall(r'Greater\(.*,|Less\(.*,|GreaterEq\(.*,|LessEq\(.*,|Greater<adept::adouble>\(.*,|Less<adept::adouble>\(.*,|GreaterEq<adept::adouble>\(.*,|LessEq<adept::adouble>\(.*,', line)[0].split("(")
        comparator = parenthesis_split[0]
        variable_1 = '('.join(parenthesis_split[1:]).split(",")[0]
        variable_2 = re.findall(r',.*?;', line)[0].rsplit(")", 1)[0]
        line = line.split("tmp")[0] + "relationhysteresis(" + tmp_to_define + ", " + variable_1 + variable_2 + ", 0., 0., " + str(index_relation) + "," + comparator + ");\n"
        return line

    ##
    # Associate the comparisons of the equations and calculated variables with the relations created for them
    # @param self : object pointer
    # @return (operator, first canonical operand, second canonical operand) -> relation index, None if it is ambiguous
    def get_relation_index_by_comparison(self):
        index_by_comparison = {}
        for fct_name, comparisons in self.reader.comparisons_dae.items():
            index_relations = self.modes.find_index_relation(fct_name)
            # some comparisons have no relation (noEvent): the association by position would be wrong
            if len(index_relations) != len(comparisons):
                continue
            for comparison, index_relation in zip(comparisons, index_relations):
                if None in comparison:
                    continue
                index_by_comparison[comparison] = None if comparison in index_by_comparison else index_relation
        return index_by_comparison

    ##
    # returns the lines that constitues the body of setF
    # @param self : object pointer
    # @return list of lines
    def get_list_for_setf(self):
        return self.list_for_setf

    ##
    # Prepares the lines that compute, once per evalJacobianColumn call, every jacobian->tmpVars[]
    # entry from the *_12jac.c file. These are intermediate derivatives (not tied to any
    # DAE equation) that other jacobian bodies read by index, so they must be refreshed
    # for the current seed vector before any equation block runs.
    # @param self : object pointer
    # @return list of lines
    def get_body_for_shared_tmp_vars(self):
        text_to_return = []
        ptrn_tmp_assign = re.compile(r'[\( ]*jacobian->tmpVars\[(?P<tmpIdx>[0-9]+)\][ \)]*/\*\s*(?P<varName>[ \w\$\.()\[\],]*?)(?:\.\$pDERA\.dummyVarA)?(?P<arrayIdx>\[[0-9]+\])? JACOBIAN_TMP_VAR\s*\*/[\) ]*=')
        var_name_to_src_fct_name = {}
        for eq in self.get_list_eq_syst():
            var_name_to_src_fct_name[eq.get_evaluated_var()] = eq.get_src_fct_name()
        for calc_var, f_calc in self.reader.list_complex_calculated_vars.items():
            var_name_to_src_fct_name[calc_var.get_name()] = f_calc.get_name()
        ptrn_comparison_line = re.compile(r'\s*tmp[0-9]+ = (?:Less|Greater)(?:Eq)?\(')
        relation_index_by_comparison = self.get_relation_index_by_comparison()
        for f in self.reader.list_func_12jac_c:
            body = f.get_body()
            assign_match = None
            for line in body:
                match = re.match(ptrn_tmp_assign, line)
                if match is not None and "$pDER" in match.group('varName'):
                    match = None
                if match is not None:
                    assign_match = match
                    break
            if assign_match is None:
                continue
            var_name = assign_match.group('varName') + (assign_match.group('arrayIdx') or '')

            with_throw = any("throwStreamPrint" in line for line in body)
            cleaned_lines = []
            for line in body:
                if has_omc_trace(line) or has_omc_equation_indexes(line) or ("infoStreamPrint" in line) \
                       or ("data->simulationInfo->needToIterate = 1") in line:
                    continue
                if "omc_assert_warning" in line and with_throw:
                    continue
                line = throw_stream_indexes(line)
                if THREAD_DATA_OMC_PARAM in line:
                    line = line.replace(THREAD_DATA_OMC_PARAM, "")
                line = sub_division_sim(line)
                line = replace_var_names(line)
                line = rewrite_tmp_operand_refs(line)
                line = replace_relationhysteresis(line)
                if ("TRACE_PUSH" in line) or ("TRACE_POP" in line) \
                        or ("const int equationIndexes[2]" in line) \
                        or "const int baseClockIndex" in line \
                        or "const int subClockIndex" in line:
                    continue
                cleaned_lines.append(line.rstrip("\n") + "\n")

            # The jacobian's branch layout doesn't line up 1:1 with the value equation's, so
            # no_event is not re-checked here; relations already reflect it (see build_relations).
            if self.create_additional_relations():
                index_relations = []
                if var_name in var_name_to_src_fct_name:
                    index_relations = self.modes.find_index_relation(var_name_to_src_fct_name[var_name])
                if len(index_relations) > 0:
                    index_relation = 0
                    for i, line in enumerate(cleaned_lines):
                        if (("Greater" in line or "Less" in line) and "relationhysteresis" not in line):
                            if index_relation < len(index_relations):
                                cleaned_lines[i] = self.transform_in_relation(line, index_relations[index_relation])
                                index_relation += 1
                else:
                    # OpenModelica merges the derivatives of variables that only differ by a constant or a sign: the
                    # condition of a variable may be in the derivative of another one, which has no relation. The
                    # relation is then found with the compared operands.
                    comparisons = self.reader.comparisons_jac.get(f.get_name(), [])
                    comparison_lines = [i for i, line in enumerate(cleaned_lines) if ptrn_comparison_line.match(line) is not None]
                    if len(comparisons) == len(comparison_lines):
                        for i, comparison in zip(comparison_lines, comparisons):
                            if relation_index_by_comparison.get(comparison) is not None:
                                cleaned_lines[i] = self.transform_in_relation(cleaned_lines[i], relation_index_by_comparison[comparison])

            text_to_return.append("  {\n")
            text_to_return.extend([ "  " + line for line in cleaned_lines ])
            text_to_return.append("  }\n")
            self.list_shared_jacobian_blocks.append(cleaned_lines)
        return text_to_return

    ##
    # prepare the symbolic jacobian of each equation, one block "if (fIndex == k) { ... return e; }" per equation
    # after the shared tmpVars: intermediate text transformed by prepare_for_evaljacobiancolumn
    # @param self : object pointer
    # @return
    def prepare_for_evaljt(self):
        if len(self.get_list_eq_syst()) == 0:
            return
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        index = 0
        calc_var_2_index = {}
        for var in self.reader.list_calculated_vars:
            calc_var_2_index[var.get_name()] = index
            index += 1
        self.list_for_evaljt.append("  jacobian->dae_cj = cj;\n\n")
        self.list_for_evaljt.append("  std::fill(jacobian->seedVars, jacobian->seedVars + data->nbVars, 0);\n")
        self.list_for_evaljt.append("  jacobian->seedVars[varIndex] = 1.;\n\n")
        # The calculated variables are read from the cache filled by the residual evaluation: evalCalculatedVarI
        # recomputes all its calculated dependencies recursively without cache, which explodes on deep chains
        for line in self.get_body_for_shared_tmp_vars():
            match = ptrn_calc_var.findall(line)
            for name in match:
                line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                        "getCalculatedVar((this)->getModelManager(), " + str(calc_var_2_index[name]) + ") /* " + name)
            self.list_for_evaljt.append(line)
        self.list_for_evaljt.append("\n")
        for eq in self.get_list_eq_syst():
            standard_eq_body = []
            standard_eq_body.append (self.ptrn_f_name %(eq.get_src_fct_name()))
            eq_body = []
            for line in eq.get_body_for_jacobian():
                match = ptrn_calc_var.findall(line)
                for name in match:
                    line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                            "getCalculatedVar((this)->getModelManager(), " + str(calc_var_2_index[name]) + ") /* " + name)
                eq_body.append(line)
            # This per-equation jacobian body re-evaluates its branch conditions from a raw
            # Greater/Less call instead of reusing the persisted/hysteresis-aware relation used
            # by the value equation (setF/evalFAdept). At an exact tie between the two compared
            # operands, the raw comparison and the cached relation can disagree on which branch
            # is active, so the derivative and the adept reference pick different branches. Same
            # substitution as get_body_for_shared_tmp_vars, so both stay consistent.
            if self.create_additional_relations():
                index_relation = 0
                index_relations = self.modes.find_index_relation(eq.get_src_fct_name())
                for i, line in enumerate(eq_body):
                    if (("Greater" in line or "Less" in line) and "relationhysteresis" not in line):
                        if index_relation < len(index_relations):
                            eq_body[i] = self.transform_in_relation(line, index_relations[index_relation])
                            index_relation += 1
            standard_eq_body.extend(eq_body)
            self.list_for_evaljt.append("  {\n")
            self.list_for_evaljt.extend(standard_eq_body)
            self.list_for_evaljt.append("  }")
            self.list_for_evaljt.append("\n\n")

        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_evaljt)

        # remove atan3, replace pow by pow_dynawo
        for index, line in enumerate(self.list_for_evaljt):
            if "omc_Modelica_Math_atan3" in line:
                line = transform_atan3_operator(line)
            if "pow(" in line:
                line = replace_pow(line)
            line = replace_relation_indexes(line, self.omc_relation_index_2_dynawo_relations_index)
            line = cast_double_backed_index_for_array_subscript(line)
            self.list_for_evaljt [index] = line

    ##
    # Prepare the bodies of evalJacobianColumn and getJacobianStructure from the text prepared by prepare_for_evaljt:
    # - evalJacobianColumn computes all the equations for one variable, the shared tmpVars once:
    #   "if (fIndex == k) { ... return e; }" becomes "{ ... dF[k] = e; }"
    # - the structure is read in the very code that is evaluated: an equation depends on the seeds it reads, directly
    #   or through the shared tmpVars, whatever the branch (a condition on a parameter, a mode or a relation). The
    #   pattern computed by OpenModelica can not be used: it only keeps the branch of the parameter values at the
    #   compilation.
    # @param self : object pointer
    # @return
    def prepare_for_evaljacobiancolumn(self):
        ptrn_eq_start = re.compile(r'^\s*if \(fIndex == (?P<index>[0-9]+)\) \{\s*$')
        ptrn_return = re.compile(r'^(?P<indent>\s*)return\s+(?P<expr>.*);\s*$')
        ptrn_tmp = re.compile(r'tmpVars\[(?P<index>[0-9]+)\]')
        ptrn_tmp_assigned = re.compile(r'tmpVars\[(?P<index>[0-9]+)\]\s*/\*[^*]*\*/\s*\)?\s*=(?!=)|&jacobian->tmpVars\[(?P<index_output>[0-9]+)\]')
        ptrn_seed = re.compile(r'seedVars\[(?P<index>[0-9]+)?')

        # seeds read by a text, None if one of them has an index that is not a literal (all the variables then)
        def get_seeds(text):
            seeds = set()
            for match in ptrn_seed.finditer(text):
                if match.group('index') is None:
                    return None
                seeds.add(int(match.group('index')))
            return seeds

        # a shared tmpVars depends on everything its block reads
        tmp_dependencies = {}
        for block in self.list_shared_jacobian_blocks:
            text = "".join(block)
            assigned = set()
            for match in ptrn_tmp_assigned.finditer(text):
                assigned.add(match.group('index') or match.group('index_output'))
            reads = set(match.group('index') for match in ptrn_tmp.finditer(text)) - assigned
            for tmp in assigned:
                tmp_dependencies[tmp] = (get_seeds(text), reads)

        resolved = {}
        def get_tmp_seeds(tmp, visiting):
            if tmp in resolved:
                return resolved[tmp]
            if tmp in visiting or tmp not in tmp_dependencies:
                return set()
            visiting.add(tmp)
            seeds, reads = tmp_dependencies[tmp]
            if seeds is not None:
                seeds = set(seeds)
                for read in reads:
                    read_seeds = get_tmp_seeds(read, visiting)
                    if read_seeds is None:
                        seeds = None
                        break
                    seeds |= read_seeds
            visiting.discard(tmp)
            resolved[tmp] = seeds
            return seeds

        # an equation block prepared by prepare_for_evaljt: "  {", name, "if (fIndex == k) {", ..., "  }" (closing the if), "  }"
        structure = {}
        eq_index = None
        eq_lines = []
        nb_returns = 0
        for line in self.list_for_evaljt:
            if eq_index is None:
                match = ptrn_eq_start.match(line)
                if match is not None:
                    eq_index = int(match.group('index'))
                    eq_lines = []
                    nb_returns = 0
                    self.list_for_evaljacobiancolumn.append("  {\n")
                    continue
                self.list_for_evaljacobiancolumn.append(line)
                continue
            if line == "  }":
                if nb_returns != 1:
                    error_exit("    Error: the symbolic jacobian of the equation " + str(eq_index) + " has " + str(nb_returns) \
                        + " return instead of one: evalJacobianColumn can not be generated.")
                text = "".join(eq_lines)
                seeds = get_seeds(text)
                if seeds is not None:
                    for tmp in set(match.group('index') for match in ptrn_tmp.finditer(text)):
                        tmp_seeds = get_tmp_seeds(tmp, set())
                        if tmp_seeds is None:
                            seeds = None
                            break
                        seeds |= tmp_seeds
                structure[eq_index] = seeds
                eq_index = None
                self.list_for_evaljacobiancolumn.append(line)
                continue
            match = ptrn_return.match(line)
            if match is not None:
                nb_returns += 1
                line = match.group('indent') + "dF[" + str(eq_index) + "] = " + match.group('expr') + ";\n"
            eq_lines.append(line)
            self.list_for_evaljacobiancolumn.append(line)
        if eq_index is not None:
            error_exit("    Error: the symbolic jacobian of the equation " + str(eq_index) + " is not closed.")

        # derivatives that are read but never computed: OpenModelica gives no equation for the derivative of a discrete,
        # integer or boolean variable, which is 0. They are written explicitly, instead of relying on the zeros of
        # the allocation of jacobian->tmpVars.
        text = "".join(self.list_for_evaljacobiancolumn)
        assigned = set(match.group('index') or match.group('index_output') for match in ptrn_tmp_assigned.finditer(text))
        ptrn_tmp_read = re.compile(r'tmpVars\[(?P<index>[0-9]+)\] /\* (?P<name>\S+?)(?:\.\$pDERA\.dummyVarA)?(?P<array>\[[0-9,]+\])? JACOBIAN_TMP_VAR \*/')
        zeros = {}
        for match in ptrn_tmp_read.finditer(text):
            if match.group('index') not in assigned:
                zeros[int(match.group('index'))] = match.group('name') + (match.group('array') or '')
        lines_for_zeros = []
        for index in sorted(zeros):
            name = zeros[index]
            var = self.reader.find_variable_from_name(name)
            if var is None or not (is_discrete_real_var(var) or is_integer_var(var) or is_bool_var(var)):
                print_warning("The symbolic derivative of " + name + " is read but never computed: it is taken as 0.")
            lines_for_zeros.append("  jacobian->tmpVars[" + str(index) + "] = 0.;  // derivative of " + name + "\n")
        self.list_for_evaljacobiancolumn = lines_for_zeros + self.list_for_evaljacobiancolumn

        self.list_for_getjacobianstructure.append("  variablesByEquation.assign(" + str(self.nb_eq_dyn) + ", std::vector<int>());\n")
        for eq_index in sorted(structure):
            seeds = structure[eq_index]
            if seeds is None:
                self.list_for_getjacobianstructure.append("  for (int j = 0; j < data->nbVars; ++j)  // index that is not a literal\n")
                self.list_for_getjacobianstructure.append("    variablesByEquation[" + str(eq_index) + "].push_back(j);\n")
            elif len(seeds) > 0:
                self.list_for_getjacobianstructure.append("  variablesByEquation[" + str(eq_index) + "] = {" + ", ".join(str(seed) for seed in sorted(seeds)) + "};\n")

    ##
    # returns the lines that constitues the body of evalJacobianColumn
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evaljacobiancolumn(self):
        return self.list_for_evaljacobiancolumn

    ##
    # returns the lines that constitues the body of getJacobianStructure
    # @param self : object pointer
    # @return list of lines
    def get_list_for_getjacobianstructure(self):
        return self.list_for_getjacobianstructure

    ##
    # returns the lines that constitues the body of setFquations
    # @param self : object pointer
    # @return list of lines
    def get_list_for_setf_equations(self):
        map_fequation = self.reader.get_map_equation_formula()
        for eq in self.get_list_eq_syst():
            index = str(eq.get_num_omc())
            fequation_index = str(eq.get_num_dyn())
            if fequation_index != '-1' and index in map_fequation.keys():
                linetoadd = "  fEquationIndex["+ fequation_index +"] = \"" + map_fequation[index] + "\";//equation_index_omc:"+index+"\n"
                self.listfor_setfequations.append(linetoadd)

        for eq in self.list_additional_equations_from_call_for_setf:
            fequation_index = str(eq.get_num_dyn())
            linetoadd = "  fEquationIndex["+ fequation_index +"] = \"call to external function " + eq.get_function_name() + " \";\n";
            self.listfor_setfequations.append(linetoadd)
        return self.listfor_setfequations

    ##
    # prepare the lines that constitues the body of setGequations
    # @param self : object pointer
    # @return list of lines
    def prepare_for_setg_equations(self):
        line_ptrn = '  gEquationIndex[%s] = " %s " ;\n'
        line_ptrn_res = '  gEquationIndex[%s] =  %s  ;\n'

        filtered_func = list(self.zc_filter.get_function_zero_crossing_description_raw_func())
        filtered_func = filtered_func[1:-1] # remove last and first elements which are "}" and "{"


        self.list_for_setgequations.append("// ---------------- boolean conditions -------------\n")
        nb_zero_crossing = 0;
        for line in filtered_func :
            self.list_for_setgequations.append(line)
            if "static const char *res[] = {" != line.strip() and "};" != line.strip():
                nb_zero_crossing +=1
        for i in range(nb_zero_crossing):
            value = "res[" + str(i) + "]"
            self.list_for_setgequations.append( line_ptrn_res %(i, value))
        self.list_for_setgequations.append("// -----------------------------\n")

        nb_root = nb_zero_crossing
        line_when_ptrn = "  // ------------- %s ------------\n"
        for r_obj in self.list_root_objects:
            if r_obj.get_num_dyn() == -1 or r_obj.get_duplicated_in_zero_crossing():
                continue
            self.list_for_setgequations.append(line_when_ptrn %(r_obj.get_when_var_name()))
            when_string = r_obj.get_when_var_name() + ":" + transform_rawbody_to_string(r_obj.get_body_for_num_relation())
            self.list_for_setgequations.append( line_ptrn % (nb_root, when_string ) )
            self.list_for_setgequations.append(" \n")
            nb_root += 1

        if self.create_additional_relations():
            self.list_for_setgequations.extend(self.modes.get_body_for_setgequations(nb_root))

        # convert native boolean variables
        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_setgequations)

    ##
    # returns the lines that constitues the body of setGquations
    # @param self : object pointer
    # @return list of lines
    def get_list_for_setg_equations(self):
        return self.list_for_setgequations


    ##
    # prepare the lines for the evalMode body
    # @param self : object pointer
    def prepare_for_evalmode(self):
        self.list_for_evalmode.append("  std::cout << \"evalMode() at t = \" << t <<\"\\n\";\n")
        self.list_for_evalmode.append("  std::cout << \"data->localData[0]->booleanVars[0] : \" << (data->localData[0]->booleanVars[0] ? \"true\" : \"false\") << \"\\n\";\n")
        self.list_for_evalmode.append("  std::cout << \"data->simulationInfo->booleanVarsPre[0] : \" << (data->simulationInfo->booleanVarsPre[0] ? \"true\" : \"false\") << \"\\n\";\n")

        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        index = 0
        calc_var_2_index = {}
        for var in self.reader.list_calculated_vars:
            calc_var_2_index[var.get_name()] = index
            index += 1
        self.list_for_evalmode.extend("  modeChangeType_t modeChangeType = NO_MODE;\n \n")
        body = []
        for line in self.modes.get_body_for_evalmode():
            match = ptrn_calc_var.findall(line)
            for name in match:
                line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                        "getCalculatedVar((this)->getModelManager(), " + str(calc_var_2_index[name]) + ") /* " + name)
            body.append(line)

        ## adding first the modes related to relations
        self.list_for_evalmode.extend(body)

        if (self.keep_continous_modelica_reinit()):
            for var_name, eq_list in self.get_map_eq_reinit_continuous().items():
                for eq in eq_list:
                    self.list_for_evalmode.append("\n  // mode linked with " + var_name + "\n")
                    self.list_for_evalmode.extend (eq.get_body_for_evalmode())
                    self.list_for_evalmode.extend("  modeChangeType = MODEL_REINIT_MODE;\n \n")
                    self.list_for_evalmode.append("\n")

        self.list_for_evalmode.append("  std::cout << \"data->localData[0]->realVars[1] : \" << data->localData[0]->realVars[1] << \"\\n\";\n")
        self.list_for_evalmode.append("  std::cout << \"data->simulationInfo->realVarsPre[1] : \" << data->simulationInfo->realVarsPre[1] << \"\\n\";\n")
        self.list_for_evalmode.append("  std::cout << \"\\n\";\n")

        self.list_for_evalmode.append("  return modeChangeType;\n")

        # convert native boolean variables
        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_evalmode)

    ##
    # returns the lines that constitues the body of evalMode
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evalmode(self):
        return self.list_for_evalmode

    ##
    # prepare the lines that constitues the body of collectSilentZ
    # @param self : object pointer
    # @return
    def prepare_for_collectsilentz(self):
        opening_bracket = "  silentZTable["
        end_of_line = " */;\n"
        already_handled = []
        for var in itertools.chain(self.reader.silent_discrete_vars_not_used_in_discr_eq, self.reader.silent_discrete_vars_not_used_in_continuous_eq):
            if var in already_handled: continue
            already_handled.append(var)
            test_param_address(var)
            address = to_param_address(var)
            index = address.split("[")[2].replace("]","")
            not_used_in_discr=var in self.reader.silent_discrete_vars_not_used_in_discr_eq
            not_used_in_cont = var in self.reader.silent_discrete_vars_not_used_in_continuous_eq
            if not_used_in_discr and not_used_in_cont:
                flag = "NotUsedInDiscreteEquations | NotUsedInContinuousEquations"
            elif not_used_in_discr:
                flag = "NotUsedInDiscreteEquations"
            else:
                flag = "NotUsedInContinuousEquations"
            if "integerDoubleVars" in address:
                self.list_for_collectsilentz.append(opening_bracket + str(int(self.nb_z) + int(index)) +"].setFlags("+flag+") /*" + var +end_of_line)
            else:
                self.list_for_collectsilentz.append(opening_bracket + index +"].setFlags("+flag+") /*" + var +end_of_line)

    ##
    # prepare the lines that constitues the body of setZ
    # @param self : object pointer
    # @return
    def prepare_for_setz(self):
        ptrn_name="\n  // -------------------- %s ---------------------\n"
        index = 0
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        calc_var_2_index = {}
        for var in self.reader.list_calculated_vars:
            calc_var_2_index[var.get_name()] = index
            index += 1
        for r_obj in self.list_root_objects:
            if r_obj.get_num_dyn() == -1 or not r_obj.get_duplicated_in_zero_crossing():
                continue
            self.list_for_setz.append(ptrn_name %(r_obj.get_when_var_name()))
            body = []
            for line in r_obj.get_body_for_num_relation():
                match = ptrn_calc_var.findall(line)
                for name in match:
                    line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                            "getCalculatedVar((this)->getModelManager(), " + str(calc_var_2_index[name]) + ") /* " + name)
                body.append(line)
            self.list_for_setz.extend(body)
            self.list_for_setz.append(" \n")

        for z_equation in self.list_z_equations:
            self.list_for_setz.append(ptrn_name %(z_equation.get_name()))
            body = []
            for line in z_equation.get_body():
                match = ptrn_calc_var.findall(line)
                for name in match:
                    line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                            "getCalculatedVar((this)->getModelManager(), " + str(calc_var_2_index[name]) + ") /* " + name)
                body.append(line)
            self.list_for_setz.extend(body)

        for int_equation in self.list_int_equations:
            self.list_for_setz.append(ptrn_name %(int_equation.get_name()))
            body = []
            for line in int_equation.get_body():
                match = ptrn_calc_var.findall(line)
                for name in match:
                    line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                            "getCalculatedVar((this)->getModelManager(), " + str(calc_var_2_index[name]) + ") /* " + name)
                body.append(line)
            self.list_for_setz.extend(body)

        if len(self.list_call_for_setz) > 0:
            self.list_for_setz.append("\n\n  // -------------- call functions ----------\n")
            for line in self.list_call_for_setz:
                line = throw_stream_indexes(line)
                line = mmc_strings_len1(line)
                line = replace_var_names(line)
                line = reference_constraint_var(line)
                line = replace_relationhysteresis(line)
                match = ptrn_calc_var.findall(line)
                for name in match:
                    line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                            "getCalculatedVar((this)->getModelManager(), " + str(calc_var_2_index[name]) + ") /* " + name)
                if "MMC_DEFSTRINGLIT" in line:
                    line = line.replace("static const MMC_DEFSTRINGLIT(","")
                    line = line.replace(");","")
                    words = line.split(",")
                    name_var = words[0]
                    value = words[2].replace("\n","")
                    line_tmp = "  const modelica_string "+str(name_var)+" = "+str(value)+";\n"
                    line_tmp = replace_var_names(line_tmp)
                    self.list_for_setz.append(line_tmp)
                elif "MMC_REFSTRINGLIT" in line:
                    line = line.replace("MMC_REFSTRINGLIT","")
                    line = replace_var_names(line)
                    self.list_for_setz.append(line)
                elif OMC_METATYPE_TMPMETA in line:
                    line_tmp = replace_modelica_strings(line)
                    line_tmp = replace_var_names(line_tmp)
                    self.list_for_setz.append(line_tmp)
                elif ("TRACE_PUSH" not in line)  and ("TRACE_POP" not in line) \
                     and ("const int equationIndexes[2]" not in line) and ("infoStreamPrint" not in line) \
                     and ("data->simulationInfo->needToIterate = 1") not in line:
                    line = replace_var_names(line)
                    self.list_for_setz.append(line)
                elif "TRACE_PUSH" in line:
                  self.list_for_setz.append("{\n")
                elif "TRACE_POP" in line:
                  self.list_for_setz.append("}\n")

            self.list_for_setz.append("\n\n")

        # convert native boolean variables
        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_setz)
        index = 0
        for line in self.list_for_setz:
            self.list_for_setz[index] = replace_relation_indexes(line, self.omc_relation_index_2_dynawo_relations_index)
            index+=1

    ##
    # returns the lines that constitues the body of setF
    # @param self : object pointer
    # @return list of lines
    def get_list_for_setz(self):
        return self.list_for_setz

    ##
    # returns the lines that constitues the body of collectSilentZ
    # @param self : object pointer
    # @return list of lines
    def get_list_for_collectsilentz(self):
        return self.list_for_collectsilentz

    ##
    # prepare the lines that constitues the body of setG
    # @param self : object pointer
    # @return
    def prepare_for_setg(self):
        line_ptrn = "  gout[%s] = ( %s ) ? ROOT_UP : ROOT_DOWN;\n"
        line_when_ptrn = "  // ------------- %s ------------\n"
        calc_var_2_index = {}
        index=0
        for var in self.reader.list_calculated_vars:
            calc_var_2_index[var.get_name()] = index
            index += 1
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR[ ]*\/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        for r_obj in self.list_root_objects:
            if r_obj.get_num_dyn() == -1 or r_obj.get_duplicated_in_zero_crossing():
                continue
            self.list_for_setg.append(line_when_ptrn %(r_obj.get_when_var_name()))
            self.list_for_setg.extend(r_obj.get_body_for_num_relation())
            self.list_for_setg.append(" \n")

        filtered_func = list(self.zc_filter.get_function_zero_crossings_raw_func())
        filtered_func = filtered_func[1:-1] # remove last and first elements which are "}" and "{"

        # sort by taking init function number read in *06inz.c
        index = 0
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        calc_var_2_index = {}
        for var in self.reader.list_calculated_vars:
            calc_var_2_index[var.get_name()] = index
            index += 1

        for line in filtered_func :
            if "gout" not in line:
                if "tmp" in line:
                    line = line.replace("tmp", "tmp_zc")
                if THREAD_DATA_OMC_PARAM in line:
                    line=line.replace(THREAD_DATA_OMC_PARAM, "")
                elif "OMC_MINIMAL_RUNTIME" in line or "measure_time_flag" in line or "#endif" in line or "const int *equationIndexes" in line:
                    continue
                line = sub_division_sim(line)
                line = throw_stream_indexes(line)
                self.list_for_setg.append(line)

        if self.create_additional_relations():
            self.list_for_setg.extend(self.modes.get_body_for_evalg_tmps())

        # print all gout at the end of the function
        nb_zero_crossing = 0;
        double_equality_term_prtn = (
            r'data->localData\[0\]->realVars\[[0-9]+\][ ]+\/\*[ \w\$\.()\[\],]*\*\/'
            r'|data->simulationInfo->realParameter\[[0-9]+\][ ]+\/\*[ \w\$\.()\[\],]*\*\/'
            r'|getCalculatedVar\(\(this\)->getModelManager\(\), [0-9]+\)[ ]+\/\*[ \w\$\.()\[\],]*\*\/'
        )
        double_equality_prtn = re.compile(
            r'\(\((?:' + double_equality_term_prtn + r')\) == \((?:' + double_equality_term_prtn + r')\)\)')
        for line in filtered_func:
            if "gout" in line:
                if "tmp" in line:
                    line = line.replace("tmp", "tmp_zc")
                line = line.replace("1 : -1;", "ROOT_UP : ROOT_DOWN;")
                match = ptrn_calc_var.findall(line)
                for name in match:
                    line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                            "getCalculatedVar((this)->getModelManager(), " + str(calc_var_2_index[name]) + ") /* " + name)
                found = re.search(double_equality_prtn, line)
                if found is not None:
                    test = "DYN::doubleEquals" + found.group(0).replace (" == ", ",")
                    line = line.replace(found.group(0), test)
                self.list_for_setg.append(line)
                nb_zero_crossing +=1

        nb_root = nb_zero_crossing
        for r_obj in self.list_root_objects:
            if r_obj.get_num_dyn() == -1 or r_obj.get_duplicated_in_zero_crossing():
                continue
            test_param_address(r_obj.get_when_var_name())
            self.list_for_setg.append( line_ptrn % (nb_root, to_param_address(r_obj.get_when_var_name())) )
            nb_root += 1

        # additional root associated to created relations
        if self.create_additional_relations():
            self.list_for_setg.extend(self.modes.get_body_for_evalg_assignments(nb_root))

        # convert native boolean variables
        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_setg)
        index = 0
        for line in self.list_for_setg:
            self.list_for_setg[index] = replace_relation_indexes(line, self.omc_relation_index_2_dynawo_relations_index)
            match = ptrn_calc_var.findall(self.list_for_setg[index])
            for name in match:
                 self.list_for_setg[index] = self.list_for_setg[index].replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                            "getCalculatedVar((this)->getModelManager(), " + str(calc_var_2_index[name]) + ") /* " + name)
            index+=1

    ##
    # returns the lines that constitues the body of setG
    # @param self : object pointer
    # @return list of lines
    def get_list_for_setg(self):
        return self.list_for_setg


    ##
    # Dump the lines of the shared and external parameters in the body of initRpar
    # @param self : object pointer
    # @return
    def dump_shared_and_external_param_in_initrpar(self):
        self.list_for_initrpar.append("  /* Setting shared and external parameters */\n")

        # Pattern of the lines of the body of initRpar
        motif = self.assignment_format
        motif_string = "%s = %s.c_str();\n"

        for par in filter(lambda x: (param_scope(x) !=  INTERNAL_PARAMETER), self.list_params_real + self.list_params_bool + self.list_params_integer + self.list_params_string):
            name_underscore = par.get_name() + "_"
            affectation_line = ""
            test_param_address(par.get_name())
            if (par in self.list_params_string):
                affectation_line = motif_string % ( to_param_address(par.get_name()) + " /* " + par.get_name() + " */", to_compile_name(name_underscore) )
            else:
                affectation_line = motif % ( to_param_address(par.get_name()) + " /* " + par.get_name() + " */", to_compile_name(name_underscore) )

            self.list_for_initrpar.append(affectation_line)

    ##
    # Dump the lines of the shared and external parameters in the body of initRpar
    # @param self : object pointer
    # @return
    def dump_internal_param_in_initrpar(self):
        self.list_for_initrpar.append("\n  // Setting internal parameters \n")

        found_init_by_param_and_at_least2lines = False # to enhance readability

        dict_line_par_by_param = {}
        pattern_num = re.compile(r',(?P<num>\d+)}')
        # Prepare initRpar lines
        for par in filter(lambda x: (param_scope(x) ==  INTERNAL_PARAMETER), self.list_params_real + self.list_params_bool + self.list_params_integer + self.list_params_string):
            # the variable is initialised through an equation (rather than a hard-coded value)
            if (not par.get_init_by_param()) and (not par.get_init_by_param_in_06inz()):
                print('failed to generate parameter setting for ' + par.get_name() + ' : no initialisation formula')
                sys.exit(1)

            start_text_getter = None
            start_text_cleaner = None
            if par.get_init_by_param():
                start_text_getter = "get_start_text"
                start_text_cleaner = "clean_start_text"
            elif par.get_init_by_param_in_06inz() :
                start_text_getter = "get_start_text_06inz"
                start_text_cleaner = "clean_start_text_06inz"

            line_par_by_param = []
            # parameters setting is order based on equation index
            lines = getattr(par, start_text_getter) ()
            num = 0
            for line in lines:
                if 'equationIndexes' in line:
                    match = re.search(pattern_num, line)
                    if match is not None:
                        num = int(match.group('num'))
                        break

            getattr (par, start_text_cleaner)() # Cleaning part of the start text

            # Add lines for enhanced reability
            if len(getattr(par, start_text_getter) ()) > 1 :
                if not found_init_by_param_and_at_least2lines:
                    line_par_by_param.append("\n")
                found_init_by_param_and_at_least2lines = True
            else:
                found_init_by_param_and_at_least2lines = False

            for L in getattr(par, start_text_getter)() :
                L = replace_var_names(L)
                L = self.string_constants_to_c_str(L)
                line_par_by_param.append(L)

            if len(getattr(par, start_text_getter)()) > 1 : line_par_by_param.append("\n") # for enhanced readability

            dict_line_par_by_param[num]=line_par_by_param

        keys = dict_line_par_by_param.keys()
        sorted_keys = sorted(keys)
        for key in sorted_keys:
            self.list_for_initrpar +=  "{\n"
            self.list_for_initrpar +=  dict_line_par_by_param[key]
            self.list_for_initrpar +=  "}\n"

    ##
    # prepare the lines that constitues the body of initRpar
    # @param self : object pointer
    # @return
    def prepare_for_initrpar(self):

        # -----------------------------------------------------------
        # Shared and external parameters
        # (possibly set through *.mo, and updated by *.par/.iidm)
        # -----------------------------------------------------------
        self.dump_shared_and_external_param_in_initrpar()
        # -----------------------------------------------------------
        # Parameters set in *.mo through a mathematical formula
        # -----------------------------------------------------------
        self.dump_internal_param_in_initrpar()

        # convert native Modelica booleans
        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_initrpar)


    ##
    # returns the lines that constitues the body of initRpar
    # @param self : object pointer
    # @return list of lines
    def get_list_for_initrpar(self):
        for line in self.list_for_initrpar:
            if "omc_Modelica_Math_atan3" in line:
                index = self.list_for_initrpar.index(line)
                line_tmp = transform_atan3_operator(line)
                self.list_for_initrpar.pop(index)
                self.list_for_initrpar.insert(index,line_tmp)
        return self.list_for_initrpar


    ##
    # prepare the lines that constitues the body of setupDataStruc
    # @param self : object pointer
    # @return
    def prepare_for_setupdatastruc(self):

        # If there are dummy vars in the main.c generated by omc, you need to
        # substract them to the following lines (in the body of "setupDataStruc(...)") :
        #   data->modelData.nStates = n1;
        #   data->modelData.nVariablesReal = n2;
        # And do (see below in this method):
        #   data->modelData.nStates = n1 - nbDummy;
        #   data->modelData.nVariablesReal = n2 - 2*nbDummy;

        self.list_for_setupdatastruc.append("  data->modelData = (MODEL_DATA *)calloc(1,sizeof(MODEL_DATA));\n");
        self.list_for_setupdatastruc.append("  data->simulationInfo = (SIMULATION_INFO *)calloc(1,sizeof(SIMULATION_INFO));\n");
        self.list_for_setupdatastruc.append("  data->simulationInfo->daeModeData = (DAEMODE_DATA *)calloc(1,sizeof(DAEMODE_DATA));\n");
        self.list_for_setupdatastruc.append("  data->nbDummy = %s;\n" % len(self.list_vars_dummy) )

        # Filtering the body lines of the function
        def filter_setup_data(line):
            if "data->modelData->n" in line : return True
            return False

        # Filtering the body lines of the function
        def filter_dae_setup_data(line):
            if "daeModeData" in line :
                return "nAuxiliaryVars" in line or "nResidualVars" in line
            return False

        filtered_func = []
        filtered_iter = filter( filter_setup_data, self.reader.setup_data_struc_raw_func.get_body() )
        filtered_iter_dae = filter( filter_dae_setup_data, self.reader.setup_dae_data_struc_raw_func.get_body() )
        filtered_func = list(filtered_iter)
        filtered_func += list(filtered_iter_dae)

        remove_const_alias_comment = " /* Remove const aliases */"
        # Change the number of zeroCrossings, real/discrete/bool vars
        for n, line in enumerate(filtered_func):
            if "data->modelData->nZeroCrossings" in line:
                line = line [ :line.find("=") ] + "= " + str(self.zc_filter.get_number_of_zero_crossings())+";\n"
                new_line = line [ :line.find(";") ] + " + " + str(self.nb_root_objects) + line[ line.find(";") : ]
                if self.create_additional_relations():
                    new_line = new_line [ :new_line.find(";") ] + " + " + str(self.nb_created_relations) + new_line[ new_line.find(";") : ]
                filtered_func[n] = new_line
            if "data->modelData->nVariablesReal" in line:
                line = line [ :line.find("=") ] + "= " + str(self.reader.nb_real_vars)+";\n"
                filtered_func[n] = line
            if "data->modelData->nDiscreteReal" in line:
                line = line [ :line.find("=") ] + "= " + str(self.reader.nb_discrete_vars)+";\n"
                filtered_func[n] = line
            if "data->modelData->nVariablesInteger" in line:
                line = line [ :line.find("=") ] + "= " + str(self.reader.nb_integer_vars)+";\n"
                filtered_func[n] = line
            if "data->modelData->nVariablesBoolean" in line:
                line = line [ :line.find("=") ] + "= " + str(self.reader.nb_bool_vars)+";\n"
                filtered_func[n] = line
            if "daeModeData->nResidualVars" in line:
                line = line [ :line.find("=") ] + "= " + str(len(self.reader.residual_vars_to_address_map))+";\n"
                filtered_func[n] = line
            if "daeModeData->nAuxiliaryVars" in line:
                line = line [ :line.find("=") ] + "= " + str(len(self.reader.auxiliary_var_to_keep) + len(self.reader.auxiliary_vars_counted_as_variables))+";\n"
                filtered_func[n] = line
            if "data->modelData->nAliasReal" in line:
                line = line [ :line.find(";") ] + " - " + str(len(list(filter(lambda x: (x.is_alias() and (is_real_const_var(x) or is_discrete_real_const_var(x))), self.list_all_vars)))) + remove_const_alias_comment + line[ line.find(";") : ]
                filtered_func[n] = line
            if "data->modelData->nAliasInteger" in line:
                line = line [ :line.find(";") ] + " - " + str(len(list(filter(lambda x: (x.is_alias() and is_integer_const_var(x)), self.list_vars_int)))) + remove_const_alias_comment + line[ line.find(";") : ]
                filtered_func[n] = line
            if "data->modelData->nAliasBoolean" in line:
                line = line [ :line.find(";") ] + " - " + str(len(list(filter(lambda x: (x.is_alias() and is_boolean_const_var(x)), self.list_vars_bool)))) + remove_const_alias_comment + line[ line.find(";") : ]
                filtered_func[n] = line
            if "daeModeData->" in line:
                line = line.replace("daeModeData", "data->simulationInfo->daeModeData")
                filtered_func[n] = line
            if "data->modelData->nRelations" in line:
                if self.create_additional_relations():
                    line = line [ :line.find(";") ] + " + " + str(self.nb_created_relations) + line[ line.find(";") : ]
                filtered_func[n] = line

        # Modification of the number of discrete variables to take into account Booleans
        # We do not change the size of the array of Boolean variables
        nb_vars_bool = len(self.list_vars_bool)
        nb_params_bool = len(self.list_params_bool)
        bool_params_plural_addon = 's' if nb_params_bool > 1 else ''
        if (nb_vars_bool > 0) or (nb_params_bool > 0):
            for n, line in enumerate(filtered_func):
                if "data->modelData->nParametersReal" in line:
                    new_line = line [ : line.find(";")] + " + " + str(nb_params_bool) \
                                    + "; // "  + str(nb_params_bool) + " boolean" + bool_params_plural_addon + " emulated as real parameter" + bool_params_plural_addon + line [line.find(";") + 1 : ]
                    filtered_func [n] = new_line
                elif "data->modelData->nParametersBoolean" in line:
                    new_line = line [ : line.find ("data->modelData->nParametersBoolean")] + "data->modelData->nParametersBoolean = 0; // all boolean parameters emulated as real parameters" + line [line.find(";") + 1 : ]
                    filtered_func [n] = new_line

        # Filling the body of setupDataStruc in the generated file
        self.list_for_setupdatastruc = self.list_for_setupdatastruc + filtered_func + ["\n"]

        self.list_for_setupdatastruc.append("  jacobian = (SYMBOLICJACOBIAN *)calloc(1,sizeof(SYMBOLICJACOBIAN));\n\n");

    ##
    # returns the lines that constitues the body of setupDataStruc
    # @param self : object pointer
    # @return list of lines
    def get_setupdatastruc(self):
        return self.list_for_setupdatastruc

    ##
    # prepare the lines that constitues the external function bodies for adept
    # @param self : object pointer
    # @param used_functions : functions used in the body of evalf adept
    # @return
    def prepare_for_evalfadept_external_call(self, used_functions):
        functions_to_dump = []
        functions_to_dump.extend(used_functions)
        list_omc_functions = self.reader.list_omc_functions
        defines = self.reader.list_functions_define
        list_functions_body = []
        ptrn_modelica_integer_cast_adouble = re.compile(r'.*\(modelica_real\)[(]*\(modelica_integer\).*')

        ptrn_define = re.compile(r'[ ]*#define (?P<symbolic>.*)\(.*\)[ ]+(?P<method>.*)\(.*\)')
        ptrn_define_with_cast = re.compile(r'[ ]*#define (?P<symbolic>.*)\(.*\)[ ]+\(\*\(.*\*\)\((?P<method>.*)\(.*\)\)\)')
        define_methods = {}
        for define in defines:
            match = re.search(ptrn_define, define.replace("sizeof(",""))
            match_cast = re.search(ptrn_define_with_cast, define.replace("sizeof(",""))
            if match is not None and match_cast is None:
                define = define.replace(match.group("method"), "@@@@@METHOD@@@@")
                define = define.replace(match.group("symbolic"), "@@@@@SYMBOLIC@@@@")
                define_methods[match.group("symbolic")] = match.group("method")
                #corresponding_func = [func for func in self.reader.list_omc_functions if func.get_name() == match.group("method")]
                #if len(corresponding_func) == 1:
                #    functions_to_dump.append(corresponding_func[0])
        while len(functions_to_dump) > 0:
            func = functions_to_dump[0]
            functions_to_dump.remove(func)
            if not is_adept_func(func, self.list_adept_structs) or func.get_name() == "derDelayImpl": continue
            if func in self.adept_external_calls_done: continue
            self.adept_external_calls_done.append(func)
            func_body = []
            func_body.append("// " + func.get_name()+"\n")
            if func.get_return_type() == "modelica_real":
                func_header = "adept::adouble " + get_adept_function_name(func) + "("
                func_header_cpp = func_header
            elif func.get_return_type().startswith('modelica_'):
                func_header = func.get_return_type() + " " + get_adept_function_name(func) + "("
                func_header_cpp = func_header
            elif func.get_return_type()== "void":
                func_header = func.get_return_type() + " "  + get_adept_function_name(func) + "("
                func_header_cpp = func.get_return_type() + " "  + get_adept_function_name(func) + "("
            else:
                func_header = func.get_return_type() + ADEPT_SUFFIX + get_adept_function_name(func) + "("
                return_type = func.get_return_type()
                if not return_type.startswith("Complex") and return_type not in GLOBAL_ADEPT_COMPLEX_TYPES:
                    return_type = MODEL_NAME_NAMESPACE + func.get_return_type()
                func_header_cpp = return_type + ADEPT_SUFFIX + get_adept_function_name(func) + "("
            for param in func.get_params():
                param_type = param.get_type()
                if param_type == "modelica_real":
                    param_type = ADEPT_DOUBLE
                elif param_type in self.list_adept_structs:
                    param_type += "_adept"
                elif param_type.replace("*","") in self.list_adept_structs:
                    param_type = param_type.replace("*","")+"_adept"+"*"
                last_char = ", "
                if param.get_index() == len(func.get_params()) - 1 :
                    last_char=") "
                func_header+=param_type + " " + param.get_name()+ last_char
                func_header_cpp+=param_type + " " + param.get_name()+ last_char
            func_body.append(func_header_cpp.replace(get_adept_function_name(func), MODEL_NAME_NAMESPACE +get_adept_function_name(func)))
            corrected_body = func.get_corrected_body()
            if len(corrected_body) > 0 and corrected_body[0] != '{\n':
                func_body.append(' {\n')
            func_header+= ";\n"
            if not ("ModelicaStandardTables_" in func_header and "getDerValue" in func_header) and "_real_array"  not in func_header:
                self.list_for_evalfadept_external_call_headers.append(func_header)
            for line in func.get_corrected_body():
                if "OMC_LABEL_UNUSED" in line: continue
                if "omc_assert" in line or "omc_terminate" in line: continue
                if ptrn_modelica_integer_cast_adouble.search(line) is not None:
                    line = line.replace("(modelica_integer)","")
                #do_continue = False
                #for struct in self.list_adept_structs:
                #    if "= (" + struct + "*)" in line:
                #        do_continue = True
                #        break
                #if do_continue: continue
                line = line.replace("modelica_real",ADEPT_DOUBLE).replace(THREAD_DATA_OMC_PARAM,"")
                for base_type in self.list_adept_structs:
                    line = line.replace(base_type + " ",base_type+ADEPT_SUFFIX)
                    line = line.replace(base_type + "* ",base_type+"_adept* ")
                    line = line.replace(base_type + "*)",base_type+"_adept*)")
                for func in list_omc_functions:
                    if func.get_name() + "(" in line or func.get_name() + " (" in line:
                        line = line.replace(func.get_name() + "(", get_adept_function_name(func) + "(")
                        line = line.replace(func.get_name() + " (", get_adept_function_name(func) + "(")
                        if func not in self.adept_external_calls_done:
                            functions_to_dump.append(func)
                for symbolic_func in define_methods:
                    if symbolic_func + "(" in line or symbolic_func + " (" in line:
                        line = line.replace(symbolic_func + "(", symbolic_func + "_adept(")
                        line = line.replace(symbolic_func + " (", symbolic_func + "_adept(")
                        func = [f for f in list_omc_functions if define_methods[symbolic_func] in f.get_name()]
                        assert(len(func) <= 1)
                        if len(func) > 0 and func[0] not in self.adept_external_calls_done:
                            functions_to_dump.append(func[0])
                func_body.append(line)
            func_body.append("\n\n")
            if not ("ModelicaStandardTables_" in func_header and "getDerValue" in func_header) and "_real_array"  not in func_header:
                list_functions_body.append(func_body)

        # Need to dump in reversed order to put the functions called by other functions in first
        for func_body in reversed(list_functions_body):
            self.list_for_evalfadept_external_call.extend(func_body)

    ##
    # replace function names and double variables by their adept equivalent when required
    # @param self : object pointer
    # @param line : line to analyze
    # @param , adept_tmp : tmp that should be converted to adept version
    # are you ready??
    def replace_adept_functions_in_line(self, line, adept_tmp):
        # Map of functions called in this line (function name -> RawOmcFunctions object)
        called_func = {}
        # result line
        line_tmp = line
        # regular expressions to find real and der variables in the parameters
        ptrn_vars = re.compile(r'data->localData\[[0-9]+\]->derivativesVars\[[0-9]+\][ ]*\/\*[ \w\$\.()\[\],]*\*\/|data->localData\[[0-9]+\]->realVars\[[0-9]+\][ ]*\/\*[ \w\$\.()\[\],]*[ ]variable[ ]\*\/|data->localData\[[0-9]+\]->realVars\[[0-9]+\][ ]*\/\*[ \w\$\.()\[\],]*[ ]*\*\/')
        ptrn_real_der_var = re.compile(r'data->localData\[[0-9]+\]->derivativesVars\[(?P<varId>[0-9]+)\][ ]*\/\*[ \w\$\.()\[\],]*\*\/')
        ptrn_real_var = re.compile(r'data->localData\[[0-9]+\]->realVars\[(?P<varId>[0-9]+)\][ ]*\/\*[ \w\$\.()\[\],]*\*\/')

        defines = self.reader.list_functions_define
        ptrn_define = re.compile(r'[ ]*#define (?P<symbolic>.*)\(.*\)[ ]+(?P<method>.*)\(.*\)')
        ptrn_define_with_cast = re.compile(r'[ ]*#define (?P<symbolic>.*)\(.*\)[ ]+\(\*\(.*\*\)\((?P<method>.*)\(.*\)\)\)')
        define_methods = {}
        for define in defines:
            match = re.search(ptrn_define, define.replace("sizeof(",""))
            match_cast = re.search(ptrn_define_with_cast, define.replace("sizeof(",""))
            if match is not None and match_cast is None:
                define = define.replace(match.group("method"), "@@@@@METHOD@@@@")
                define = define.replace(match.group("symbolic"), "@@@@@SYMBOLIC@@@@")
                corresponding_func = [func for func in self.reader.list_omc_functions if func.get_name() == match.group("method")]
                if len(corresponding_func) == 1:
                    symbolic = RawOmcFunctions()
                    symbolic.body = corresponding_func[0].body
                    symbolic.signature = corresponding_func[0].signature
                    symbolic.name = match.group("symbolic")
                    symbolic.return_type = corresponding_func[0].return_type
                    symbolic.params = corresponding_func[0].params
                    symbolic.corrected_body = corresponding_func[0].corrected_body
                    define_methods[match.group("symbolic")] = symbolic


        # step 1: collect all functions called in this line
        for func in self.reader.list_omc_functions:
            if (func.get_name() + "(" in line_tmp or func.get_name() + " (" in line_tmp):
                called_func[func.get_name()] = func
        for symbolic_func in define_methods:
            func = define_methods[symbolic_func]
            if (symbolic_func + "(" in line or symbolic_func + " (" in line):
                #if not is_adept_func(func, self.list_adept_structs) : continue
                called_func[symbolic_func] = func

        # step 2: replace whatever needs to be replaced
        if len(called_func) > 0:
            # filter whatever is assigned in this line
            line_split_by_equal = line.split('=')
            if(len(line_split_by_equal) >= 2):
                call_line = line_split_by_equal[0] + " = "
                func_call_line = line_split_by_equal[1]
            else:
                call_line = ""
                func_call_line = line_split_by_equal[0]
            # Split this line at each function call ('(') and parameter (',')
            # the commas are dropped by the split, so remember which tokens start a new parameter
            line_split = []
            after_comma = []
            pending_comma = False
            for part in re.split(r'(\()', func_call_line):
                for k, sub_part in enumerate(part.split(',')):
                    pending_comma = pending_comma or k > 0
                    for token in re.split(r'(\))', sub_part):
                        if token and len(token.strip()) > 0:
                            line_split.append(token)
                            after_comma.append(pending_comma)
                            pending_comma = False

            # stack (FILO) containing the function called sorted by call stack
            stack_func_called = []
            # same size as stack_func_called
            # each index contains the first id of line_split at which the first parameter of the corresponding function is found
            stack_param_idx_func_called = []
            idx = 0

            # True if the first function of the stack requires adept inputs, False otherwise
            main_func_is_adept = False

            while idx < len(line_split):
                l = line_split[idx]

                # handle (data->... /* .. */) and (SHOULD NOT BE USED - CALCULATED VAR /* .. */)
                if l =='(' and idx < len(line_split) - 1 and \
                   (line_split[idx + 1].startswith("data") or line_split[idx + 1].startswith("SHOULD NOT BE USED")):
                    idx+=1
                    l+=line_split[idx].strip()
                    idx+=1
                    l+=line_split[idx].strip()

                #hack to handle the case data->localData[0]->derivativesVars[...] /* der(a) STATE_DER /
                if l.endswith("/* der("):
                    idx+=1
                    l+=line_split[idx]
                    idx+=1
                    l+=line_split[idx]
                #hack to handle cast

                if l.endswith("STATE("):
                    idx+=1
                    l+=line_split[idx]
                    idx+=1
                    l+=line_split[idx]
                    if l[-1].isdigit():
                        # case data->localData[0]->realVars[...] /* .. STATE(1,...) */
                        idx+=1
                        l+=", " +line_split[idx]
                    # final )
                    idx+=1
                    l+=line_split[idx]
                    if l[-1] == ')':
                        # final */
                        idx+=1
                        l+=line_split[idx]

                if l.endswith("modelica_integer") or l.endswith("modelica_real") or l.endswith("modelica_boolean"):
                    idx+=1
                    l+=line_split[idx]
                    call_line+= l
                    idx+=1
                    continue

                # handle &(output) and &output
                if l == "&":
                    idx+=1
                    l+=line_split[idx].strip()
                    if line_split[idx] =="(":
                        idx+=1
                        l+=line_split[idx].strip()
                        idx+=1
                        l+=line_split[idx].strip()

                #Filter empty indexes
                if len(l) == 0:
                    idx+=1
                    continue

                #Put back any opening parenthesis into the final line
                if l =='(':
                    call_line+= l
                    idx+=1
                    continue
                if l ==')':
                    call_line+= l
                    idx+=1
                    continue
                if l ==';':
                    call_line+= l
                    idx+=1
                    continue

                #Is there a function call in this index?
                function_found = None
                for func_name in called_func:
                    if func_name in l:
                        function_found = func_name
                        break

                if function_found is not None:
                    #First case: there is a function call here.
                    # Push it on the stack
                    stack_func_called.append(function_found)
                    stack_param_idx_func_called.append(0)
                    idx+=1
                    # Replace this function by its adept equivalent only if
                    # - this function has an adept equivalent
                    # - the main function has an adept equivalent if this function is called as a parameter
                    # if this is the first function is the stack, set the flag main_func_is_adept
                    if (len(stack_func_called) == 1 or main_func_is_adept) and is_adept_func(called_func[function_found], self.list_adept_structs):
                        do_it = False
                        for tmp in adept_tmp:
                            if (function_found+"( "+tmp in line) or (function_found+"("+tmp in line) :
                                do_it = True
                        if not do_it :
                            do_it = (function_found != "derDelayImpl" and "_wrap_vars" not in function_found)
                        if do_it:
                            call_line += l.replace(function_found, get_adept_function_name(called_func[function_found]))
                        else:
                            call_line += l
                        if do_it and len(stack_func_called) == 1:
                            main_func_is_adept = True
                    else:
                        call_line += l
                    l = line_split[idx]
                    assert(l == '(')
                    call_line += l
                    idx+=1

                elif len(stack_func_called) == 0:
                    #Second case: no function being currently called, lets go to the next index
                    # e.g. a + f(...)
                    call_line+= l
                    if call_line[-1] == ';':
                        call_line += "\n"
                    idx+=1
                else :
                    #Third case: parameter of the latest function in the stack

                    # Get the name of the function currently called (latest index of the stack)
                    func = called_func[stack_func_called[len(stack_func_called) - 1]]
                    # Get the id of the param currently analyzed
                    curr_param_idx = stack_param_idx_func_called[len(stack_param_idx_func_called) - 1]

                    param = func.get_params()[curr_param_idx]
                    if len(stack_param_idx_func_called) > 0:
                        stack_param_idx_func_called[len(stack_param_idx_func_called) - 1]+=1

                    # a parameter may be an expression spanning several tokens, e.g. (x) + 2.0 or -(x):
                    # gather the tokens up to the next comma or to the parenthesis closing the call
                    # (unless a function is called inside, which keeps the token by token treatment)
                    depth = 0
                    while idx < len(line_split) - 1:
                        next_token = line_split[idx + 1]
                        if depth == 0 and (after_comma[idx + 1] or next_token == ')'):
                            break
                        if any(func_name in next_token for func_name in called_func):
                            break
                        if next_token == '(':
                            depth += 1
                        elif next_token == ')':
                            depth -= 1
                        idx += 1
                        l += next_token if next_token in ('(', ')') or l.endswith('(') else " " + next_token.strip()

                    # if this function is either:
                    # - has no equivalent adept function
                    # - called as a parameter of a non adept function
                    # and this parameter is a real input, transform the input so that it calls the double value of the adept double
                    if (not is_adept_func(func, self.list_adept_structs) or not main_func_is_adept) \
                    and param.get_is_input() and param.get_type() == "modelica_real":
                        match_global = ptrn_vars.findall(l) # Is this a word that matches the regex?
                        ptrn_name_with_tag = re.compile(r'\/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
                        ptrn_name_no_tag = re.compile(r'\/\* (?P<varName>[\w\$\.()\[\],]*) \*\/')
                        for name in match_global:
                            name_match = ptrn_name_with_tag.search(name)
                            if name_match is None:
                                name_match = ptrn_name_no_tag.search(name)
                            resolved_address = to_param_address(name_match.group('varName')) if name_match is not None else None
                            resolved_der = re.match(r'data->localData\[[0-9]+\]->derivativesVars\[(?P<varId>[0-9]+)\]', resolved_address) if resolved_address is not None else None
                            resolved_real = re.match(r'data->localData\[[0-9]+\]->realVars\[(?P<varId>[0-9]+)\]', resolved_address) if resolved_address is not None else None
                            if resolved_der is not None:
                                l = l.replace(name, "xd[" + resolved_der.group('varId')+"].value()")
                            elif resolved_real is not None:
                                l = l.replace(name, "x[" + resolved_real.group('varId')+"].value()")
                            elif resolved_address is not None and resolved_address.startswith("SHOULD NOT BE USED - CALCULATED VAR"):
                                l = l.replace(name, resolved_address + " /* " + name_match.group('varName') + " variable */")
                            elif resolved_address is not None:
                                l = l.replace(name, resolved_address)
                            else:
                                match = ptrn_real_der_var.search(l)
                                if match is not None:
                                    l = l.replace(name, "xd[" + match.group('varId')+"].value()")
                                match = ptrn_real_var.search(l)
                                if match is not None:
                                    l = l.replace(name, "x[" + match.group('varId')+"].value()")
                    call_line += l
                    add_comma = True
                    if curr_param_idx == len(func.get_params()) - 1 \
                        or (curr_param_idx > 1 and func.get_name() == "array_alloc_scalar_real_array" \
                            and curr_param_idx == int(re.search(r'array_alloc_scalar_real_array_adept\(&[\(]*tmp[0-9]+[\)]*, (?P<nbparams>[0-9]+)', call_line).group('nbparams')) + 1):
                        # This is the last parameter, we need to pop the function
                        stack_func_called.pop()
                        stack_param_idx_func_called.pop()
                        if len(stack_param_idx_func_called) > 0:
                            stack_param_idx_func_called[len(stack_param_idx_func_called) - 1]+=1
                            func = called_func[stack_func_called[len(stack_func_called) - 1]]
                            while len(stack_param_idx_func_called) > 0 and \
                              stack_param_idx_func_called[len(stack_param_idx_func_called) - 1] >= len(func.get_params()):
                                stack_func_called.pop()
                                stack_param_idx_func_called.pop()
                                if (len(stack_param_idx_func_called) > 0):
                                    func = called_func[stack_func_called[len(stack_func_called) - 1]]

                        if len(stack_param_idx_func_called) == 0:
                            # end of main function
                            main_func_is_adept = False
                        if len(stack_func_called) == 0:
                            add_comma = False
                        if len(stack_func_called) == 1 and \
                            stack_param_idx_func_called[len(stack_param_idx_func_called) - 1] > len(called_func[stack_func_called[len(stack_func_called) - 1]].get_params()) - 1:
                            add_comma = False
                    if add_comma:
                        while idx + 1 < len(line_split) and line_split[idx + 1] == ')':
                            call_line+= ')'
                            idx+=1
                        call_line += ','
                    idx+=1
            line_tmp = call_line + "\n"
        return line_tmp

    ##
    # Replace the calculated variables read in a line of evalFAdept by an adept evaluation:
    # the system variables they depend on are gathered from x/xd and evalCalculatedVarIAdept is called on them
    # @param self : object pointer
    # @param line : line to transform
    # @param ptrn_calc_var : regular expression matching the calculated variable markers
    # @param calc_var_2_index : calculated variable name -> calculated variable index
    # @return the transformed line
    def replace_calc_vars_by_adept_call(self, line, ptrn_calc_var, calc_var_2_index):
        for name in ptrn_calc_var.findall(line):
            calc_var_index = str(calc_var_2_index[name])
            calc_var_adept_call = "\n".join([
                "[&]() {",
                "  std::vector<int> calcVarIndexes;",
                "  getIndexesOfVariablesUsedForCalculatedVarI(" + calc_var_index + ", calcVarIndexes);",
                "  std::vector<adept::adouble> calcVarX(calcVarIndexes.size());",
                "  std::vector<adept::adouble> calcVarXP(calcVarIndexes.size());",
                "  for (size_t k = 0; k < calcVarIndexes.size(); ++k) {",
                "    calcVarX[k] = x[calcVarIndexes[k]];",
                "    calcVarXP[k] = xd[calcVarIndexes[k]];",
                "  }",
                "  return evalCalculatedVarIAdept(" + calc_var_index + ", 0, calcVarX, calcVarXP); /* " + name + " */",
                "}()"])
            line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                    calc_var_adept_call + " /* " + name)
        return line

    ##
    # prepare the lines that constitues the body of evalFAdept
    # @param self : object pointer
    # @return
    def prepare_for_evalfadept(self):
        # In comment, we give the correspondence name var -> expression in vectors x, xd or rpar
        list_omc_functions = self.reader.list_omc_functions
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        index = 0
        calc_var_2_index = {}
        for var in self.reader.list_calculated_vars:
            calc_var_2_index[var.get_name()] = index
            index += 1
        defines = self.reader.list_functions_define
        ptrn_define = re.compile(r'[ ]*#define (?P<symbolic>.*)\(.*\)[ ]+(?P<method>.*)\(.*\)')
        ptrn_define_with_cast = re.compile(r'[ ]*#define (?P<symbolic>.*)\(.*\)[ ]+\(\*\(.*\*\)\((?P<method>.*)\(.*\)\)\)')
        define_methods = {}
        for define in defines:
            match = re.search(ptrn_define, define.replace("sizeof(",""))
            match_cast = re.search(ptrn_define_with_cast, define.replace("sizeof(",""))
            if match is not None and match_cast is None:
                define = define.replace(match.group("method"), "@@@@@METHOD@@@@")
                define = define.replace(match.group("symbolic"), "@@@@@SYMBOLIC@@@@")
                corresponding_func = [func for func in list_omc_functions if func.get_name() == match.group("method")]
                if len(corresponding_func) == 1:
                    define_methods[match.group("symbolic")] = corresponding_func[0]
        self.list_for_evalfadept.append("  /*\n")
        for v in self.list_vars_syst + self.list_vars_der:
            if v.get_name() in self.reader.auxiliary_vars_counted_as_variables : continue
            self.list_for_evalfadept.append( "    %s : %s\n" % (to_compile_name(v.get_name()), v.get_dynawo_name()) )
        self.list_for_evalfadept.append("\n")

        self.list_for_evalfadept.append("  */\n")

        auxiliary_var_to_keep_sorted = sorted(self.reader.auxiliary_var_to_keep)
        for name in auxiliary_var_to_keep_sorted:
            self.list_for_evalfadept.append("  adept::adouble " + name +";\n")
        list_residual_vars_for_sys_build = sorted(self.reader.residual_vars_to_address_map.keys())
        for name in list_residual_vars_for_sys_build:
            self.list_for_evalfadept.append("  adept::adouble " + name +";\n")
        # Recovery of the text content of the equations that evaluate the system's vars
        # and 2-step treatment:
        #   Replacement of "modelica_real" by "adept::adouble"
        #   Replacement of "Greater" and "Less" by "Greater<adept::adouble>" and "Less<adept::adouble>"
        #   Replacement of "GreaterEq" and "LessEq" by "GreaterEq<adept::adouble>" and "LessEq<adept::adouble>"
        # - vars (of the system) used to evaluate it are replaced by x[i], xd[i] or rpar[i]
        # thanks to the translator (the discreet vars are not replaced)

        # ... Transpose to translate
        #     vars [ var or der(var) ] --> [ x[i]  xd[i] or rpar[i] ]
        trans = Transpose(self.reader.auxiliary_vars_to_address_map, self.reader.residual_vars_to_address_map)

        map_eq_reinit_continuous = self.get_map_eq_reinit_continuous()

        num_ternary = 0
        used_functions = []
        tmp_ptrn = re.compile(r'tmp(?P<index>[0-9]+)')
        for eq in self.get_list_eq_syst():
            var_name = eq.get_evaluated_var()
            var_name_without_der = var_name [4 : -1] if 'der(' == var_name [ : 4] else var_name
            if var_name not in self.reader.fictive_continuous_vars_der:
                line = self.ptrn_f_name % eq.get_src_fct_name()
                self.list_for_evalfadept.append(line)

                # We recover the text of the equations
                standard_body_with_standard_external_call = eq.get_body_for_evalf_adept()
                standard_body = []
                index_relation = 0

                no_event_nodes = []
                if var_name in self.reader.var_name_to_mixed_residual_vars_types:
                    no_event_nodes = self.reader.var_name_to_mixed_residual_vars_types[var_name].get_no_event()
                index_if = 0

                adept_tmp = []
                # We need to know it temporary variables are used as adept or not
                for line in standard_body_with_standard_external_call:
                    for func in list_omc_functions:
                        if (func.get_name() + "(" in line or func.get_name() + " (" in line):
                            if not is_adept_func(func, self.list_adept_structs) : continue
                            index = line.find(func.get_name() + "(", 0, len(line))
                            if index == -1:
                                index = line.find(func.get_name() + " (", 0, len(line))
                            if index != -1:
                                [call, end_pos] = get_argument(line, index)
                                split_call = call.replace(func.get_name() + "(","").replace(func.get_name() + " (","").split(',')
                                for param in split_call:
                                    match = tmp_ptrn.search(param)
                                    if match is not None and "tmp" + match.group('index') not in adept_tmp:
                                        adept_tmp.append("tmp" + match.group('index'))
                modif = True
                ptrn_complex_tmp = re.compile(r'\s*(?P<type>.*)\s* tmp[0-9]+;')
                ptrn_complex_tmp_assign = re.compile(r'\s*(?P<type>.*)\s* (?P<tmp_assigned>tmp[0-9]+) = (?P<tmp>tmp[0-9]+);')
                ptrn_complex_tmp_assign2 = re.compile(r'\s*(?P<type>.*)\s* (?P<tmp_assigned>tmp[0-9]+).* = .*data->localData\[0\]->realVars.*;')
                while modif:
                    modif = False
                    for line in standard_body_with_standard_external_call:
                        match = ptrn_complex_tmp_assign.search(line)
                        if match is not None and match.group('tmp') in adept_tmp and match.group('tmp_assigned') not in adept_tmp:
                            modif = True
                            adept_tmp.append(match.group('tmp_assigned'))
                        match = ptrn_complex_tmp_assign2.search(line)
                        if match is not None and match.group('tmp_assigned') not in adept_tmp:
                            modif = True
                            adept_tmp.append(match.group('tmp_assigned'))

                for line in standard_body_with_standard_external_call:
                    for func in list_omc_functions:
                        if (func.get_name() + "(" in line or func.get_name() + " (" in line):
                            if not is_adept_func(func, self.list_adept_structs) : continue
                            used_functions.append(func)
                    for symbolic_func in define_methods:
                        func = define_methods[symbolic_func]
                        if (symbolic_func + "(" in line or symbolic_func + " (" in line):
                            if not is_adept_func(func, self.list_adept_structs) : continue
                            used_functions.append(func)
                    line = replace_combi_table_jacobian_adept(line)
                    line = self.replace_adept_functions_in_line(line, adept_tmp)

                    if self.create_additional_relations() and (("Greater" in line or "Less" in line) and "relationhysteresis" not in line and not no_event_nodes[index_if]):
                        index_relations = self.modes.find_index_relation(eq.get_src_fct_name())
                        assert(len(index_relations) > 0 and index_relation < len(index_relations))
                        line = self.transform_in_relation(line, index_relations[index_relation])
                        index_relation+=1

                    # Remap the relation indexes while each relationhysteresis call still fits on one line:
                    # the calculated-variable lambda inserted below spans several lines, and the final
                    # replace_relation_indexes pass cannot parse a call broken across lines any more.
                    line = replace_relation_indexes(line, self.omc_relation_index_2_dynawo_relations_index)

                    line = self.replace_calc_vars_by_adept_call(line, ptrn_calc_var, calc_var_2_index)

                    ptrn_complex_tmp = re.compile(r'\s*(?P<type>.*)\s* tmp[0-9]+;')
                    match = ptrn_complex_tmp.search(line)
                    if match is not None and match.group('type') in self.list_adept_structs:
                        if eq.complex_eq:
                            line = line.replace(match.group('type'), match.group('type')+"_adept")
                        for tmp in adept_tmp:
                            if tmp in line:
                                line = line.replace(match.group('type'), match.group('type')+"_adept")

                    if "else" in line:
                        index_if +=1
                    if "fmin" in line:
                        index_if +=1
                    if "fmax" in line:
                        index_if +=1
                    standard_body.append(line)

                # Build the whole equation body as if clauses linked with reinit
                # the standard equation body is written in the last else section
                body = []
                if self.keep_continous_modelica_reinit() \
                   and ((var_name in map_eq_reinit_continuous) or (var_name_without_der in map_eq_reinit_continuous)):
                    var_name_modelica_reinit = var_name if var_name in map_eq_reinit_continuous else var_name_without_der
                    eq_list = map_eq_reinit_continuous [var_name_modelica_reinit]
                    first_eq = True
                    for eq in eq_list:
                        if (not first_eq):
                            body.append("  else ")
                        body.extend (eq.get_body_for_evalf_adept())
                        body.append("\n")

                    body.append("  else \n")
                    body.append("  { \n")
                    body.extend(standard_body)
                    body.append("  } \n")
                else:
                    body.append("  {\n")
                    body.extend(standard_body)
                    body.append("\n  }\n")

                trans.set_txt_list(body)
                body_translated = trans.translate()

                # transformation of ternary operators:
                body_to_transform = False
                for line in body_translated:
                    if "?" in line:
                        body_to_transform = True
                        break

                if body_to_transform:
                    body_translated = transform_ternary_operator(body_translated,num_ternary)
                    num_ternary += 1

                # convert native boolean variables
                convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], body_translated)

                # Transformed equation is incorporated in the function to be printed
                self.list_for_evalfadept.extend(body_translated)

                self.list_for_evalfadept.append("\n\n")

        if len(self.list_call_for_setf) > 0:
            self.list_for_evalfadept.append("  // -------------- call functions ----------\n")
            external_function_call_body = self.filter_external_function_call()
            trans.set_txt_list(external_function_call_body)
            external_function_call_body = trans.translate()
            transposed_function_call_body = []

            adept_tmp = []
            for line in external_function_call_body:
                for func in list_omc_functions:
                    if (func.get_name() + "(" in line or func.get_name() + " (" in line):
                        if not is_adept_func(func, self.list_adept_structs) : continue
                        index = line.find(func.get_name() + "(", 0, len(line))
                        if index == -1:
                            index = line.find(func.get_name() + " (", 0, len(line))
                        if index != -1:
                            [call, end_pos] = get_argument(line, index)
                            split_call = call.replace(func.get_name() + "(","").replace(func.get_name() + " (","").split(',')
                            for param in split_call:
                                match = tmp_ptrn.search(param)
                                if match is not None and "tmp" + match.group('index') not in adept_tmp:
                                    adept_tmp.append("tmp" + match.group('index'))
            modif = True
            ptrn_complex_tmp = re.compile(r'\s*(?P<type>.*)\s* tmp[0-9]+;')
            ptrn_complex_tmp_assign = re.compile(r'\s*(?P<type>.*)\s* (?P<tmp_assigned>tmp[0-9]+) = (?P<tmp>tmp[0-9]+);')
            ptrn_complex_tmp_assign2 = re.compile(r'\s*(?P<type>.*)\s* (?P<tmp_assigned>tmp[0-9]+).* = .*data->localData\[0\]->realVars.*;')
            while modif:
                modif = False
                for line in external_function_call_body:
                    match = ptrn_complex_tmp_assign.search(line)
                    if match is not None and match.group('tmp') in adept_tmp and match.group('tmp_assigned') not in adept_tmp:
                        modif = True
                        adept_tmp.append(match.group('tmp_assigned'))
                    match = ptrn_complex_tmp_assign2.search(line)
                    if match is not None and match.group('tmp_assigned') not in adept_tmp:
                        modif = True
                        adept_tmp.append(match.group('tmp_assigned'))

            for line in external_function_call_body:
                for func in list_omc_functions:
                    if func.get_name() + "(" in line or func.get_name() + " (" in line:
                        if not is_adept_func(func, self.list_adept_structs) : continue
                        used_functions.append(func)
                for symbolic_func in define_methods:
                    func = define_methods[symbolic_func]
                    if (symbolic_func + "(" in line or symbolic_func + " (" in line):
                        if not is_adept_func(func, self.list_adept_structs) : continue
                        used_functions.append(func)
                line = replace_combi_table_jacobian_adept(line)
                line = self.replace_adept_functions_in_line(line, adept_tmp)
                if "double external_call_" in line:
                    line = line.replace("double external_call_","adept::adouble external_call_")
                for type in self.list_adept_structs:
                    line = line.replace(type + " ",type+ADEPT_SUFFIX)
                line = line.replace("f[","res[")
                line = transform_line_adept(line)
                # the inputs of the call may be calculated variables (e.g. a record built from them)
                line = self.replace_calc_vars_by_adept_call(line, ptrn_calc_var, calc_var_2_index)
                transposed_function_call_body.append(line)

            self.list_for_evalfadept.extend(transposed_function_call_body)

            for eq in self.list_additional_equations_from_call_for_setf:
                line = self.ptrn_f_name % eq.get_src_fct_name()
                self.list_for_evalfadept.append(line)

                # We recover the text of the equations
                standard_body = []
                standard_body.append("  ")
                standard_body.extend(eq.get_body_for_evalf_adept())
                trans.set_txt_list(standard_body)
                standard_body = trans.translate()
                standard_body.append ("\n"  )
                self.list_for_evalfadept.extend(standard_body)

        self.prepare_for_evalfadept_external_call(used_functions)

        for index, line in enumerate(self.list_for_evalfadept):
            self.list_for_evalfadept[index] = replace_relation_indexes(line, self.omc_relation_index_2_dynawo_relations_index)


    ##
    # returns the lines that constitues the body of evalFAdept
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evalfadept(self):
        for line in self.list_for_evalfadept:
            if "omc_Modelica_Math_atan3" in line:
                index = self.list_for_evalfadept.index(line)
                line_tmp = transform_atan3_operator_evalf(line)
                self.list_for_evalfadept [index] = line_tmp
        return self.list_for_evalfadept
    ##
    # returns the lines that contains a copy of the external functions for adept
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evalfadept_external_call(self):
        return self.list_for_evalfadept_external_call
    ##
    # returns the lines that contains a copy of the external functions headers for adept
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evalfadept_external_call_headers(self):
        return self.list_for_evalfadept_external_call_headers

    ##
    # prepare the lines that constitues the body of externalCalls
    # @param self : object pointer
    # @return
    def prepare_for_externalcalls(self):
        for func in self.reader.list_omc_functions:
            # if function does not start with omc_ we do not add it
            name = func.get_name()
            if name[0:4] != 'omc_' and not name.startswith("Complex_")and not name.startswith("Dynawo_Types_")and not name.startswith("Dynawo_Connectors_") \
            and not name.startswith("Modelica_ComplexBlocks_Interfaces_Complex"):
                self.erase_func.append(name)
                continue

            self.list_for_externalcalls.append("\n")
            signature = func.get_signature()
            name_to_fill = MODEL_NAME_NAMESPACE+name
            signature = signature.replace(name, name_to_fill)

            return_type = func.get_return_type()
            # type is not a predefined type
            if (return_type !="void" and return_type[0:9] != 'modelica_' and return_type[0:10] != 'real_array'):
                new_return_type =MODEL_NAME_NAMESPACE+return_type
                signature = signature.replace(return_type, new_return_type, 1)

            signature = signature.replace('threadData_t *threadData,','').replace('threadData_t *threadData ,','')
            if "combiTable1Ds1" in signature:
                signature = signature.replace('modelica_real _tableAvailable','modelica_real /*_tableAvailable*/')
            if "Modelica_ComplexBlocks_Interfaces_Complex" in signature or "Complex_" in signature:
                signature = signature.replace(")",") const")

            self.list_for_externalcalls.append(signature)
            new_body = []
            for line in func.get_body():
                if OMC_METATYPE_TMPMETA in line:
                    new_body.append(replace_modelica_strings(line))
                elif "FILE_INFO info" not in line:
                    line = line.replace(THREAD_DATA_OMC_PARAM ,"")
                    line = line.replace("MMC_STRINGDATA","")
                    line = sub_division_sim(line)
                    new_body.append(line)
            self.list_for_externalcalls.extend(new_body)
            func.set_corrected_body(new_body)


    ##
    # prepare the lines that constitues the header of externalCalls
    # @param self : object pointer
    # @return
    def prepare_for_externalcalls_header(self):
        self.list_for_externalcalls_header.append("#pragma GCC diagnostic ignored \"-Wunused-parameter\"\n")
        tmp_list = self.reader.list_internal_functions
        for func in self.erase_func:
            for line in self.reader.list_internal_functions:
                if func in line:
                    tmp_list.remove(line)

        self.list_adept_structs.append("real_array")
        ptrn_define = re.compile(r'[ ]*#define (?P<symbolic>.*)\(.*\)[ ]+(?P<method>.*)\(.*\)')
        ptrn_define_with_cast = re.compile(r'[ ]*#define (?P<symbolic>.*)\(.*\)[ ]+\(\*\(.*\*\)\((?P<method>.*)\(.*\)\)\)')
        for define in self.reader.list_functions_define:
            self.list_for_externalcalls_header.append(define.replace("td,",""))
            match = re.search(ptrn_define, define.replace("sizeof(",""))
            match_cast = re.search(ptrn_define_with_cast, define.replace("sizeof(",""))
            if match is not None and match_cast is None:
                define = define.replace(match.group("method"), "@@@@@METHOD@@@@")
                define = define.replace(match.group("symbolic"), "@@@@@SYMBOLIC@@@@")
                self.list_for_evalfadept_external_call_headers.append(define.replace("@@@@@METHOD@@@@", match.group("method")+"_adept").replace("@@@@@SYMBOLIC@@@@", match.group("symbolic")+"_adept").replace("td,",""))

        ptrn_struct = re.compile(r'.*typedef struct .*{.*')
        ptrn_struct_end = re.compile(r'\s*}\s*(?P<name>.*)\s*;')
        ptrn_typedef = re.compile(r'\s*typedef (?P<name1>.*) (?P<name2>.*);')
        adept_reading_struct = False
        adept_struct_start = 0
        for line in tmp_list:
            if 'threadData_t *threadData,' in line:
                line = line.replace("threadData_t *threadData,","")
            if 'threadData_t *threadData ,' in line:
                line = line.replace("threadData_t *threadData ,","")
            if "Modelica_ComplexBlocks_Interfaces_Complex" in line or "Complex_" in line:
                line = line.replace(");",") const;")
            self.list_for_externalcalls_header.append(line)
            match_end = ptrn_struct_end.search(line)
            if adept_reading_struct and match_end is not None and match_end.group('name').strip() in GLOBAL_ADEPT_COMPLEX_TYPES:
                del self.list_for_evalfadept_external_call_headers[adept_struct_start:]
                self.list_adept_structs.append(match_end.group('name').strip())
                adept_reading_struct = False
                continue
            match = ptrn_struct.search(line)
            if match is not None:
                adept_struct_start = len(self.list_for_evalfadept_external_call_headers)
                self.list_for_evalfadept_external_call_headers.append(line)
                adept_reading_struct = True
            elif adept_reading_struct:
                match_end = ptrn_struct_end.search(line)
                if match_end is not None:
                    adept_reading_struct = False
                    self.list_adept_structs.append(match_end.group('name'))
                    self.list_for_evalfadept_external_call_headers.append(line.replace(match_end.group('name'), match_end.group('name')+"_adept"))
                elif "modelica_real" in line:
                    self.list_for_evalfadept_external_call_headers.append(line.replace("modelica_real", ADEPT_DOUBLE))
                else:
                    line_tmp = line
                    for struct in self.list_adept_structs:
                        if struct in line_tmp:
                            line_tmp = line_tmp.replace(struct, struct+"_adept")
                    self.list_for_evalfadept_external_call_headers.append(line_tmp)
            elif "typedef" in line:
                match_typedef = ptrn_typedef.search(line)
                if match_typedef is not None:
                    base_name =  match_typedef.group('name1')
                    new_name = match_typedef.group('name2')
                    if base_name in self.list_adept_structs:
                        if "typedef Complex" not in line and new_name not in GLOBAL_ADEPT_COMPLEX_TYPES:
                            self.list_for_evalfadept_external_call_headers.append("typedef " + base_name +ADEPT_SUFFIX + new_name + ADEPT_SUFFIX +";\n")
                        self.list_adept_structs.append(new_name)




    ##
    # returns the lines that constitues the body of externalCalls
    # @param self : object pointer
    # @return list of lines
    def get_list_for_externalcalls(self):
        return self.list_for_externalcalls

    ##
    # returns the lines that constitues the header of externalCalls
    # @param self : object pointer
    # @return list of lines
    def get_list_for_externalcalls_header(self):
        return self.list_for_externalcalls_header

    ##
    # prepare the lines for the shared parameters default value setting
    # @param self : object pointer
    # @return
    def prepare_for_setsharedparamsdefaultvalue(self):
        # -----------------------------------------------------------
        # Parameters default value set in *.mo
        # -----------------------------------------------------------
        self.list_for_setsharedparamsdefault.append("\n   // Propagating shared parameters default value \n")
        self.list_for_setsharedparamsdefault.append("\n   // This value may be updated later on through *.par/*.iidm data \n")
        parameters_set_name = 'parametersSet'
        create_parameter_pattern = '  ' + parameters_set_name + '->createParameter("%s", %s);\n'
        local_name_prefix = "_internal"
        all_parameters_names = {}

        # define local parameters
        lines_local_par_definition = []
        for par in filter(lambda x: (param_scope(x) ==  SHARED_PARAMETER), self.list_params_real + self.list_params_bool + self.list_params_integer + self.list_params_string):
            local_par_name = to_compile_name(par.get_name()) + local_name_prefix
            all_parameters_names [par.get_name()] = local_par_name
            par_value_type = par.get_value_type_c()
            if (par_value_type == "string"):
                par_value_type = "std::string"
            line_local_par_definition = '  %s %s;\n' % (par_value_type, local_par_name)
            lines_local_par_definition.append (line_local_par_definition)
        lines_local_par_definition.append('\n')

        # create and fill parameters' set
        self.list_for_setsharedparamsdefault.append('  std::shared_ptr<parameters::ParametersSet> ' + parameters_set_name + ' = parameters::ParametersSetFactory::newParametersSet("SharedModelicaParameters");\n')

        line_par_other = []
        for par in filter(lambda x: (param_scope(x) ==  SHARED_PARAMETER), self.list_params_real + self.list_params_bool + self.list_params_integer + self.list_params_string):
                init_val = par.get_start_text()[0]
                local_par_name = all_parameters_names [par.get_name()]

                # add quotes
                if is_param_string (par):
                    if init_val != "" :
                        init_val = '"' + str(init_val) + '"'
                    else:
                        init_val = '""'
                else:
                    if init_val == "":
                        init_val = "0.0"

                line_value_setting = "  %s = %s; \n" % (local_par_name, init_val)
                line_par_other.append (line_value_setting)
                line_modelica_params = create_parameter_pattern % (to_compile_name(self.replace_table_name(par.get_name())), local_par_name)
                line_par_other.append (line_modelica_params)

        # concatenation of lists
        self.list_for_setsharedparamsdefault += lines_local_par_definition
        self.list_for_setsharedparamsdefault += line_par_other

        self.list_for_setsharedparamsdefault.append('  return parametersSet;\n')

        # convert native Modelica booleans
        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items] + [all_parameters_names[par.get_name()] for par in filter(lambda x: (param_scope(x) ==  SHARED_PARAMETER), self.list_params_bool)], self.list_for_setsharedparamsdefault)

    ##
    # returns the lines describing shared parameters initial value setting
    # @param self : object pointer
    # @return list of lines
    def get_list_for_setsharedparamsdefaultvalue(self):
        return self.list_for_setsharedparamsdefault

    ##
    # prepare the lines that constitues the body of setParameters
    # @param self : object pointer
    # @return
    def prepare_for_setparams(self):
        # Pattern of the body lines of setParameters
        motif_double = "  %s = params->getParameter(\"%s\")->getDouble();\n"
        motif_bool =  "  %s = params->getParameter(\"%s\")->getBool();\n"
        motif_string =  "  %s = params->getParameter(\"%s\")->getString();\n"
        motif_integer = "  %s = params->getParameter(\"%s\")->getInt();\n"

        for par in filter(lambda x: (param_scope(x) !=  INTERNAL_PARAMETER), self.list_params_real + self.list_params_bool + self.list_params_integer + self.list_params_string):
            motif = None
            if (par in self.list_params_real):
                motif = motif_double
            elif (par in self.list_params_bool):
                motif = motif_bool
            elif (par in self.list_params_integer):
                motif = motif_integer
            elif (par in self.list_params_string):
                motif = motif_string

            line = motif % ( to_compile_name(par.get_name())+"_", to_compile_name(self.replace_table_name(par.get_name())) )
            self.list_for_setparams.append(line)

        # convert native boolean variables
        convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], self.list_for_setparams)

    ##
    # returns the lines that constitues the body of setParameters
    # @param self : object pointer
    # @return list of lines
    def get_list_for_setparams(self):
        return self.list_for_setparams

    ##
    # returns the lines that declares non-internal real parameters
    # @param self : object pointer
    # @return list of lines
    def get_list_params_real_not_internal_for_h(self):
        return list(filter(lambda x: (param_scope(x) !=  INTERNAL_PARAMETER), self.list_params_real))

    ##
    # returns the lines that declares non-internal boolean parameters
    # @param self : object pointer
    # @return list of lines
    def get_list_params_bool_not_internal_for_h(self):
        return list(filter(lambda x: (param_scope(x) !=  INTERNAL_PARAMETER), self.list_params_bool))

    ##
    # returns the lines that declares non-internal string parameters
    # @param self : object pointer
    # @return list of lines
    def get_list_params_string_not_internal_for_h(self):
        return list(filter(lambda x: (param_scope(x) !=  INTERNAL_PARAMETER), self.list_params_string))

    ##
    # returns the lines that declares non-internal integer parameters
    # @param self : object pointer
    # @return list of lines
    def get_list_params_integer_not_internal_for_h(self):
        return list(filter(lambda x: (param_scope(x) !=  INTERNAL_PARAMETER), self.list_params_integer))

    ##
    # returns the lines that should be included in header to define variables
    # @param self : object pointer
    # @return
    def get_list_definitions_for_h (self):
        return self.list_for_definition_header

    ##
    # Prepare the lines that should be included in header to define variables
    # @param self : object pointer
    # @return
    def prepare_for_definitions_for_h (self):
        variable_definitions = []
        index_residual_var = 0
        auxiliary_var_to_keep_sorted = sorted(self.reader.auxiliary_var_to_keep)
        for dae_var in auxiliary_var_to_keep_sorted:
            variable_definitions.append("#define $P"+ dae_var + " data->simulationInfo->daeModeData->auxiliaryVars["+str(index_residual_var)+"]\n")
            index_residual_var +=1

        lines_to_write = variable_definitions

        self.list_for_definition_header.extend (lines_to_write)



    ##
    # prepare the lines that constitues the body of evalStaticYType_omc
    # @param self : object pointer
    # @return
    def prepare_for_evalstaticytype(self):
        ind = 0
        mixed_var = []
        external_diff_var = []
        for eq in self.get_list_eq_syst():
            var_name = eq.get_evaluated_var()
            if var_name in self.reader.var_name_to_differential_dependency_variables:
                diff_vars = self.reader.var_name_to_differential_dependency_variables[var_name]
                for tables in diff_vars:
                    for diff_var in tables:
                        if diff_var not in mixed_var:
                            if self.reader.var_name_to_eq_type[var_name] == MIXED:
                                mixed_var.append(diff_var)
                            elif diff_var in self.reader.fictive_continuous_vars or diff_var in self.reader.fictive_optional_continuous_vars:
                                external_diff_var.append(diff_var)
        for v in self.list_vars_syst:
            if v.get_name() in self.reader.auxiliary_vars_counted_as_variables : continue
            if v in self.reader.list_calculated_vars : continue
            if v.get_name() not in mixed_var:
                spin = "DIFFERENTIAL"
                var_ext = ""
                if is_alg_var(v) :
                    spin = "ALGEBRAIC"
                if v.get_name() in self.reader.dummy_der_variables:
                    spin = "DIFFERENTIAL"
                if v.get_name() in self.reader.fictive_continuous_vars and v.get_name() not in external_diff_var:
                  spin = "EXTERNAL"
                  var_ext = "- external variables"
                elif v.get_name() in self.reader.fictive_optional_continuous_vars and v.get_name() not in external_diff_var:
                  spin = "OPTIONAL_EXTERNAL"
                  var_ext = "- optional external variables"
                line = "   yType[ %s ] = %s;   /* %s (%s) %s */\n" % (str(ind), spin, to_compile_name(v.get_name()), v.get_type(), var_ext)
                self.list_for_evalstaticytype.append(line)
            ind += 1

    ##
    # prepare the lines that constitues the body of evalDynamicYType_omc
    # @param self : object pointer
    # @return
    def prepare_for_evaldynamictype(self):
        ind = 0
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        diff_var_to_eq = {}
        for eq in self.get_list_eq_syst():
            var_name = eq.get_evaluated_var()
            if self.reader.var_name_to_eq_type[var_name] == MIXED and var_name in self.reader.var_name_to_differential_dependency_variables:
                diff_vars = self.reader.var_name_to_differential_dependency_variables[var_name]
                for tables in diff_vars:
                    for diff_var in tables:
                        if diff_var not in diff_var_to_eq:
                            diff_var_to_eq[diff_var] = []
                        if eq not in  diff_var_to_eq[diff_var]:
                            diff_var_to_eq[diff_var].append(eq)

        if len(diff_var_to_eq) == 0: return

        alg_vars = []
        for v in self.list_vars_syst:
            if v.get_name() in self.reader.auxiliary_vars_counted_as_variables : continue
            if v in self.reader.list_calculated_vars : continue
            if v.get_name() in diff_var_to_eq:
                print_info("Variable " + v.get_name() + " has a dynamic type.")
                self.list_for_evaldynamicytype.append("  yType[ %s ] = ALGEBRAIC /* %s */; \n" % (str(ind), v.get_name()))
            alg_vars.append(v)
            ind += 1

        for eq in self.get_list_eq_syst():
            var_name = eq.get_evaluated_var()
            if (self.reader.var_name_to_eq_type[var_name] == MIXED or self.reader.var_name_to_eq_type[var_name] == DIFFERENTIAL) \
                and var_name in self.reader.var_name_to_differential_dependency_variables:
                if eq.get_evaluated_var() in self.reader.var_name_to_mixed_residual_vars_types:
                    body = replace_equations_in_a_if_statement_y(eq.get_body_for_setf(), \
                                                                self.reader.var_name_to_mixed_residual_vars_types[eq.get_evaluated_var()], \
                                                                alg_vars, diff_var_to_eq, 4)
                    convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], body)
                    for i, line in enumerate(body):
                        match = ptrn_calc_var.findall(line)
                        for name in match:
                            body[i] = body[i].replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                    "evalCalculatedVarI(" + str(self.dic_calc_var_index[name]) + ") /* " + name)
                    if len(body) > 0:
                        self.list_for_evaldynamicytype.append("  {\n")
                        self.list_for_evaldynamicytype.extend(body)
                        self.list_for_evaldynamicytype.append("  }\n")


    ##
    # returns the lines that constitues the body of evalStaticYType_omc
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evalstaticytype(self):
        return self.list_for_evalstaticytype

    ##
    # returns the lines that constitues the body of evalDynamicYType_omc
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evaldynamicytype(self):
        return self.list_for_evaldynamicytype

    ##
    # prepare the lines that constitues the body of evalDynamicFType
    # @param self : object pointer
    # @return
    def prepare_for_evaldynamicftype(self):
        ind = 0
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[ \w\$\.()\[\],]*) [\w\(\),\.]+ \*\/')
        for eq in self.get_list_eq_syst():
            var_name = eq.get_evaluated_var()
            if var_name not in self.reader.fictive_continuous_vars_der and not self.reader.is_auxiliary_vars(var_name):
                if eq.get_type() == MIXED:
                    self.list_for_evaldynamicftype.append("  {\n")
                    self.list_for_evaldynamicftype.append("    propertyF_t type = ALGEBRAIC_EQ;\n")
                    body = replace_equations_in_a_if_statement(eq.get_body_for_setf(), self.reader.var_name_to_mixed_residual_vars_types[var_name], \
                                                               "type = ALGEBRAIC_EQ;\n", "type = DIFFERENTIAL_EQ;\n", 4)
                    convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], body)
                    for i, line in enumerate(body):
                        match = ptrn_calc_var.findall(line)
                        for name in match:
                            body[i] = body[i].replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                    "evalCalculatedVarI(" + str(self.dic_calc_var_index[name]) + ") /* " + name)
                    self.list_for_evaldynamicftype.extend(body)
                    line = "     fType[ %s ] = type;\n" % (str(ind))
                    self.list_for_evaldynamicftype.append(line)
                    self.list_for_evaldynamicftype.append("  }\n")
                ind += 1

        for eq in self.list_additional_equations_from_call_for_setf:
            var_name = eq.get_evaluated_var()
            if var_name not in self.reader.fictive_continuous_vars_der and not self.reader.is_auxiliary_vars(var_name):
                if eq.get_type() == MIXED:
                    self.list_for_evaldynamicftype.append("  {\n")
                    self.list_for_evaldynamicftype.append("    propertyF_t type = ALGEBRAIC_EQ;\n")
                    body = replace_equations_in_a_if_statement(eq.get_body_for_setf(), self.reader.var_name_to_mixed_residual_vars_types[var_name], \
                                                               "type = ALGEBRAIC_EQ;\n", "type = DIFFERENTIAL_EQ;\n", 4)
                    convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], body)
                    for i, line in enumerate(body):
                        match = ptrn_calc_var.findall(line)
                        for name in match:
                            body[i] = body[i].replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                    "evalCalculatedVarI(" + str(self.dic_calc_var_index[name]) + ") /* " + name)
                    self.list_for_evaldynamicftype.extend(body)
                    line = "     fType[ %s ] = type;\n" % (str(ind))
                    self.list_for_evaldynamicftype.append(line)
                    self.list_for_evaldynamicftype.append("  }\n")
                ind += 1
    ##
    # prepare the lines that constitues the body of evalStaticFType
    # @param self : object pointer
    # @return
    def prepare_for_evalstaticftype(self):
        ind = 0
        assign_ftype_line = "   fType[ %s ] = %s;\n"
        for eq in self.get_list_eq_syst():
            var_name = eq.get_evaluated_var()
            if var_name not in self.reader.fictive_continuous_vars_der and not self.reader.is_auxiliary_vars(var_name):
                if eq.get_type() == DIFFERENTIAL:
                    spin = "DIFFERENTIAL_EQ"
                    line = assign_ftype_line % (str(ind), spin)
                    self.list_for_evalstaticftype.append(line)
                elif eq.get_type() == ALGEBRAIC:
                    spin = "ALGEBRAIC_EQ" # no derivatives in the equation
                    line = assign_ftype_line % (str(ind), spin)
                    self.list_for_evalstaticftype.append(line)
                ind += 1

        for eq in self.list_additional_equations_from_call_for_setf:
            var_name = eq.get_evaluated_var()
            if var_name not in self.reader.fictive_continuous_vars_der and not self.reader.is_auxiliary_vars(var_name):
                if eq.get_type() == DIFFERENTIAL:
                    spin = "DIFFERENTIAL_EQ"
                    line = assign_ftype_line % (str(ind), spin)
                    self.list_for_evalstaticftype.append(line)
                elif eq.get_type() == ALGEBRAIC:
                    spin = "ALGEBRAIC_EQ" # no derivatives in the equation
                    line = assign_ftype_line % (str(ind), spin)
                    self.list_for_evalstaticftype.append(line)
                ind += 1
    ##
    # returns the lines that constitues the body of evalStaticFType
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evalstaticftype(self):
        return self.list_for_evalstaticftype
    ##
    # returns the lines that constitues the body of evalDynamicFType
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evaldynamicftype(self):
        return self.list_for_evaldynamicftype


    ##
    # decrease by 1 the index in a variable belonging to a Modelica table so that indexes are between 0->SIZE-1 (C++ style)
    # @param match : current match
    def replace_table_index(self, match):
        return "["+str(int(match.group('varIndex')) - 1)+"]"

    ##
    # Test if the variable is from a table indexed from 1->N. If it is the case, decrease by 1 the indexes to match c++ style
    # @param match : current match
    def replace_table_name(self, var_name):
        ptrn_table = re.compile(r'\[(?P<varIndex>[0-9]+)\]')
        first_table_index = re.sub(ptrn_table,"[0]" , var_name)
        if to_param_address(first_table_index) is None:
            return re.sub(ptrn_table, self.replace_table_index, var_name)
        return var_name
    ##
    # prepare the lines that constitues the body of setVariables
    # @param self : object pointer
    # @return
    def prepare_for_setvariables(self):
        line_ptrn_native_state = '  variables.push_back (VariableNativeFactory::createState ("%s", %s, %s));\n'
        line_ptrn_native_calculated = '  variables.push_back (VariableNativeFactory::createCalculated ("%s", %s, %s));\n'
        line_ptrn_alias =  '  variables.push_back (VariableAliasFactory::create ("%s", "%s", %s, %s));\n'
        # Static POD table: avoids generating one std::string construction and one factory call per variable (huge functions, costly to compile)
        line_ptrn_table = '    {"%s", %s, %s, %s, %s},\n'

        # tuples (name, alias name or None, type, negated, is calculated)
        variables_data = []
        # System vars
        for v in self.list_all_vars:
            if v.get_name() in self.reader.auxiliary_vars_counted_as_variables : continue
            if v in self.reader.list_calculated_vars: continue # will be done in a second time to make sure we first declare the const variables and then the others
            if is_when_var(v): continue
            name = to_compile_name(self.replace_table_name(v.get_name()))

            negated = "true" if v.get_alias_negated() else "false"
            if is_real_const_var(v):
                variables_data.append((name, None, v.get_dyn_type(), "false", True)) # never negated as the value given in Y0 is already the good one
            elif is_const_var(v):
                variables_data.append((name, None, v.get_dyn_type(), "false", False))
            elif v.is_alias():
                alias_name = to_compile_name(self.replace_table_name(v.get_alias_name()))
                variables_data.append((name, alias_name, v.get_dyn_type(), negated, False))
            else:
                variables_data.append((name, None, v.get_dyn_type(), negated, False))
        for v in self.reader.list_calculated_vars:
            name = to_compile_name(self.replace_table_name(v.get_name()))
            variables_data.append((name, None, v.get_dyn_type(), "false", True))

        push_back_threshold = 8
        if len(variables_data) < push_back_threshold:
            for (name, alias_name, dyn_type, negated, is_calculated) in variables_data:
                if alias_name is not None:
                    line = line_ptrn_alias % (name, alias_name, dyn_type, negated)
                elif is_calculated:
                    line = line_ptrn_native_calculated % (name, dyn_type, negated)
                else:
                    line = line_ptrn_native_state % (name, dyn_type, negated)
                self.list_for_setvariables.append(line)
            return

        self.list_for_setvariables.append("  struct VariableData {\n")
        self.list_for_setvariables.append("    const char* name;\n")
        self.list_for_setvariables.append("    const char* aliasName;\n")
        self.list_for_setvariables.append("    typeVar_t type;\n")
        self.list_for_setvariables.append("    bool negated;\n")
        self.list_for_setvariables.append("    bool isCalculated;\n")
        self.list_for_setvariables.append("  };\n")
        self.list_for_setvariables.append("  static const VariableData variableArray[] = {\n")
        for (name, alias_name, dyn_type, negated, is_calculated) in variables_data:
            alias = "\"" + alias_name + "\"" if alias_name is not None else "nullptr"
            calculated = "true" if is_calculated else "false"
            self.list_for_setvariables.append(line_ptrn_table % (name, alias, dyn_type, negated, calculated))
        self.list_for_setvariables.append("  };\n")
        self.list_for_setvariables.append("  variables.reserve(variables.size() + " + str(len(variables_data)) + ");\n")
        self.list_for_setvariables.append("  for (const VariableData& variableData : variableArray) {\n")
        self.list_for_setvariables.append("    if (variableData.aliasName != nullptr)\n")
        self.list_for_setvariables.append("      variables.push_back(VariableAliasFactory::create(variableData.name, variableData.aliasName, variableData.type, variableData.negated));\n")
        self.list_for_setvariables.append("    else if (variableData.isCalculated)\n")
        self.list_for_setvariables.append("      variables.push_back(VariableNativeFactory::createCalculated(variableData.name, variableData.type, variableData.negated));\n")
        self.list_for_setvariables.append("    else\n")
        self.list_for_setvariables.append("      variables.push_back(VariableNativeFactory::createState(variableData.name, variableData.type, variableData.negated));\n")
        self.list_for_setvariables.append("  }\n")

    ##
    # returns the lines that constitues the body of setVariables
    # @param self : object pointer
    # @return list of lines
    def get_list_for_setvariables(self):
        return self.list_for_setvariables

    ##
    # prepare the lines that constitues the body of defineParameters
    # @param self : object pointer
    # @return
    def prepare_for_defineparameters(self):

        all_parameters = self.list_params_real + self.list_params_bool + self.list_params_integer + self.list_params_string

        push_back_threshold = 8
        if len(all_parameters) >= push_back_threshold:
            # Static POD table: avoids generating one std::string construction per parameter (costly to compile)
            self.list_for_defineparameters.append("  struct ParameterModelerData {\n")
            self.list_for_defineparameters.append("    const char* name;\n")
            self.list_for_defineparameters.append("    typeVarC_t valueType;\n")
            self.list_for_defineparameters.append("    parameterScope_t scope;\n")
            self.list_for_defineparameters.append("  };\n")
            self.list_for_defineparameters.append("  static const ParameterModelerData parameterModelerArray[] = {\n")
            line_ptrn = "    {\"%s\", %s, %s},\n"
        else:
            line_ptrn = "  parameters.push_back(ParameterModeler(\"%s\", %s, %s));\n"

        # Les parametres
        for par in all_parameters:
            par_type = param_scope_str (param_scope (par))
            name = to_compile_name(self.replace_table_name(par.get_name()))
            value_type = par.get_value_type_c().upper()
            line = line_ptrn %( name, "VAR_TYPE_"+value_type, par_type)
            self.list_for_defineparameters.append(line)

        if len(all_parameters) >= push_back_threshold:
            self.list_for_defineparameters.append("  };\n")

            self.list_for_defineparameters.append("  parameters.reserve(parameters.size() + " + str(len(all_parameters)) + ");\n")
            self.list_for_defineparameters.append("  for (const ParameterModelerData& parameterModelerData : parameterModelerArray)\n")
            self.list_for_defineparameters.append("  {\n")
            self.list_for_defineparameters.append("    parameters.push_back(ParameterModeler(parameterModelerData.name, parameterModelerData.valueType, parameterModelerData.scope));\n")
            self.list_for_defineparameters.append("  }\n")

    ##
    # returns the lines that constitues the body of defineParameters
    # @param self : object pointer
    # @return list of lines
    def get_list_for_defineparameters(self):
        return self.list_for_defineparameters

    ##
    # prepare the lines that constitues the body of defineElements
    # @param self : object pointer
    # @return
    def prepare_for_defelem(self):

        push_back_threshold = 8
        if len(self.list_elements) >= push_back_threshold:
            # Static POD table: avoids generating one std::string construction per element (costly to compile)
            self.list_for_defelem.append("  struct ElementData {\n")
            self.list_for_defelem.append("    const char* name;\n")
            self.list_for_defelem.append("    const char* id;\n")
            self.list_for_defelem.append("    Element::typeElement type;\n")
            self.list_for_defelem.append("  };\n")
            self.list_for_defelem.append("  static const ElementData elementArray1[] = {\n")
            motif1 = "    {\"%s\", \"%s\", Element::%s},\n"
        else:
            motif1 = "  elements.push_back(Element(\"%s\",\"%s\",Element::%s));\n"

        # # First part of defineElements (...)
        for elt in self.list_elements :
            elt_name = self.replace_table_name(elt.get_element_name())
            elt_short_name = self.replace_table_name(elt.get_element_short_name())
            line =""
            if not elt.is_structure() :
                line = motif1 % ( to_compile_name(elt_short_name), to_compile_name(elt_name), "TERMINAL" )
            else :
                line = motif1 % ( to_compile_name(elt_short_name), to_compile_name(elt_name), "STRUCTURE" )
            self.list_for_defelem.append(line)

        if len(self.list_elements) >= push_back_threshold:
            self.list_for_defelem.append("  };\n")

            self.list_for_defelem.append("  elements.reserve(elements.size() + " + str(len(self.list_elements)) + ");\n")
            self.list_for_defelem.append("  for (const ElementData& elementData : elementArray1)\n")
            self.list_for_defelem.append("  {\n")
            self.list_for_defelem.append("    elements.push_back(Element(elementData.name, elementData.id, elementData.type));\n")
            self.list_for_defelem.append("  }\n")

        self.list_for_defelem.append("\n") # Empty line

        # Second part of defineElements (...)
        nb_links = sum(len(elt.list_elements) for elt in self.list_elements)
        if nb_links >= push_back_threshold:
            self.list_for_defelem.append("  static const int subElementArray[][2] = {\n")
            for elt in self.list_elements :
                for sub_elt in elt.list_elements :
                    self.list_for_defelem.append("    {%s, %s},\n" % (elt.get_element_num(), sub_elt.get_element_num()))
            self.list_for_defelem.append("  };\n")
            self.list_for_defelem.append("  for (const auto& subElement : subElementArray)\n")
            self.list_for_defelem.append("  {\n")
            self.list_for_defelem.append("    elements[subElement[0]].subElementsNum().push_back(subElement[1]);\n")
            self.list_for_defelem.append("  }\n")
        else:
            for elt in self.list_elements :
                elt.print_link(self.list_for_defelem)

        self.list_for_defelem.append("\n") # Empty line

        if len(self.list_elements) >= push_back_threshold:
            self.list_for_defelem.append("  struct MapElementData {\n")
            self.list_for_defelem.append("    const char* id;\n")
            self.list_for_defelem.append("    int num;\n")
            self.list_for_defelem.append("  };\n")
            self.list_for_defelem.append("  static const MapElementData mapElementArray[] = {\n")
            motif2 = "    {\"%s\", %s},\n"
        else:
            motif2 = "  mapElement[\"%s\"] = %d;\n"

        # Third part of defineElements (...)
        for elt in self.list_elements :
            elt_name = self.replace_table_name(elt.get_element_name())
            elt_index = elt.get_element_num()
            # The structure itself
            line = motif2 % (to_compile_name(elt_name), elt_index)
            self.list_for_defelem.append(line)

        if len(self.list_elements) >= push_back_threshold:
            self.list_for_defelem.append("  };\n")

            self.list_for_defelem.append("  for (const MapElementData& mapElementData : mapElementArray)\n")
            self.list_for_defelem.append("  {\n")
            self.list_for_defelem.append("    mapElement[mapElementData.id] = mapElementData.num;\n")
            self.list_for_defelem.append("  }\n")


    ##
    # returns the lines that constitues the body of defineElements
    # @param self : object pointer
    # @return list of lines
    def get_list_for_defelem(self):
       return self.list_for_defelem

    ##
    # prepare the lines that constitues the defines for literal constants
    # @param self : object pointer
    # @return
    def prepare_for_literalconstants(self):
        list_literal = self.reader.list_vars_literal
        for var in list_literal:
            words = var.split()
            name = None
            if len(words) > 1:
                name = words[1]
            if '#define' in var and "_data" in var and "modelica_real" not in var:
                name = name.replace("_data","")
                # deletion of the define
                var = var.replace("#define", "const std::string")
                var = var.replace("_data", "")
                # add the = between name and variable
                var = var.replace(name, str(name) + " = ")
                var = var.replace("\n", " ")
                define = str(var) + ";\n"
                self.list_for_literalconstants.append(define)

            elif 'static const modelica_integer' in var:
                #var = var.replace("_data", "")
                var = var.replace ("static const", "const")

                self.list_for_literalconstants.append(var)

            elif 'static _index_t' in var and 'dims' in var:
                self.list_for_literalconstants.append(var)

            elif 'static base_array_t const' in var:
                var = var.replace ("static ", "")
                self.list_for_literalconstants.append(var)

            elif 'static integer_array' in var:
                var = var.replace ("static ", "")
                self.list_for_literalconstants.append(var)

            elif 'static real_array' in var:
                var = var.replace ("static ", "")
                self.list_for_literalconstants.append(var)

    ##
    # prepare the lines that constitues the body for evalCalculatedVars
    # @param self : object pointer
    # @return
    def prepare_for_evalcalculatedvars(self):
        closing_bracket = "] /* "
        index = 0
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[\w\$\.()\[\],]*)[ \w\(\),\.]*\*\/')
        calc_var_2_index = {}
        for var in self.reader.list_calculated_vars:
            calc_var_2_index[var.get_name()] = index
            index += 1

        list_omc_functions = self.reader.list_omc_functions
        name_func_to_search = {}
        for func in list_omc_functions:
            name_func_to_search[func.get_name()] = func

        ptrn_evaluated_var = re.compile(r'\(data->localData(?P<var>\S*)[ ]*\/\*(?P<varName>[ \w\$\.()\[\],]*)\*\/\)[ ]* = [ ]*(?P<rhs>[^;]+);')
        var_name_to_src_fct_name = {}
        for eq in self.get_list_eq_syst():
            var_name_to_src_fct_name[eq.get_evaluated_var()] = eq.get_src_fct_name()
        for calc_var, f in self.reader.list_complex_calculated_vars.items():
            var_name_to_src_fct_name[calc_var.get_name()] = f.get_name()
        for var in self.reader.list_calculated_vars:
            expr = self.reader.dic_calculated_vars_values[var.get_name()]
            if type(expr)==list:
                body = []
                for line in expr:
                    if "throwStreamPrint" in line:
                        with_throw = True
                        break
                for line in expr:
                    if "omc_assert_warning" in line and with_throw:
                        continue
                    if "infoStreamPrintWithEquationIndexes" in line:
                        continue
                    match = re.search(ptrn_evaluated_var, line)
                    function_found = False
                    if match is not None:
                        for name in name_func_to_search:
                            if name+"(" in line or name +" (" in line:
                                variables_to_replace = self.find_variables_set_by_omc_function(line, name_func_to_search[name], lambda var_name: True)
                                global_pattern_index = 0
                                (line, dic_var_name_to_temporary_name, global_pattern_index) = self.replace_var_names_by_temporary_and_build_dictionary(line, variables_to_replace, global_pattern_index)
                                for name in dic_var_name_to_temporary_name.keys():
                                    body.append("    modelica_real " + dic_var_name_to_temporary_name[name]+ " = 0." + " /* " + name + "*/;\n")
                                function_found = True
                                break
                        if not function_found:
                            line = ptrn_evaluated_var.sub(r'  return \g<3>;', line)
                            line = line.replace("return ",  "calculatedVars[" + str(calc_var_2_index[var.get_name()])+closing_bracket + var.get_name() + "*/ = ")
                    line_tmp = transform_line(line)
                    line_tmp = throw_stream_indexes(line_tmp)
                    match = ptrn_calc_var.findall(line_tmp)
                    for name in match:
                        if function_found and var.get_name() == name:
                            line_tmp = line_tmp.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                        "&external_call_tmp /* " + name)
                        elif (var.get_name(), name) in self.reader.calc_var_cycle_back_edges:
                            # this reference closes a calculated-variable dependency cycle: the target
                            # was (or will be) computed earlier/later in this same pass, so read it
                            # directly from the local buffer instead of recursively re-evaluating it
                            line_tmp = line_tmp.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                        "calculatedVars[" + str(calc_var_2_index[name]) + "] /* " + name)
                        else:
                            line_tmp = line_tmp.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                        "evalCalculatedVarI(" + str(calc_var_2_index[name]) + ") /* " + name)
                    body.append(line_tmp)
                    if function_found :
                        body.append("    calculatedVars[" + str(calc_var_2_index[var.get_name()])+closing_bracket + var.get_name() + "*/ = " + dic_var_name_to_temporary_name[var.get_name()] +";\n")
                convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], body)
                # Same substitution of the created relations as in evalCalculatedVarI (prepare_for_evalcalculatedvari):
                # without it, evalCalculatedVars used the raw comparison (current state) while evalCalculatedVarI
                # used relationsPre, so the cache mixed both semantics (e.g. a dead zone output computed as
                # "outside" next to its downstream gain computed as "inside").
                var_name = var.get_name()
                if self.create_additional_relations() and var_name in var_name_to_src_fct_name:
                    no_event_nodes = []
                    if var_name in self.reader.var_name_to_mixed_residual_vars_types:
                        no_event_nodes = self.reader.var_name_to_mixed_residual_vars_types[var_name].get_no_event()
                    index_if = 0
                    index_relation = 0
                    index_relations = self.modes.find_index_relation(var_name_to_src_fct_name[var_name])
                    for i, line in enumerate(body):
                        is_no_event_node = index_if < len(no_event_nodes) and no_event_nodes[index_if]
                        if (("Greater" in line or "Less" in line) and "relationhysteresis" not in line and not is_no_event_node):
                            if index_relation < len(index_relations):
                                body[i] = self.transform_in_relation(line, index_relations[index_relation])
                                index_relation += 1
                        if "else" in line:
                            index_if += 1
                        if "fmin" in line:
                            index_if += 1
                        if "fmax" in line:
                            index_if += 1
                self.list_for_evalcalculatedvars.extend(body)
            else:
                expr = transform_line(expr)
                match = ptrn_calc_var.findall(expr)
                for name in match:
                    if (var.get_name(), name) in self.reader.calc_var_cycle_back_edges:
                        expr = expr.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                        "calculatedVars[" + str(calc_var_2_index[name]) + "] /* " + name)
                    else:
                        expr = expr.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                        "evalCalculatedVarI(" + str(calc_var_2_index[name]) + ") /* " + name)
                self.list_for_evalcalculatedvars.append("  calculatedVars[" + str(calc_var_2_index[var.get_name()])+closing_bracket + var.get_name() + "*/ = " + expr+";\n")

        for index, line in enumerate(self.list_for_evalcalculatedvars):
            self.list_for_evalcalculatedvars[index] = replace_relation_indexes(line, self.omc_relation_index_2_dynawo_relations_index)

    ##
    # return the list of lines that constitues the body of evalCalculatedVars
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evalcalculatedvars(self):
        return self.list_for_evalcalculatedvars

    ##
    # insert a write to the calculated variables cache right before each return statement of a
    # calculated variable's body, so that other members of the same dependency cycle can read it
    # @param self : object pointer
    # @param body : lines of the calculated variable's body
    # @param var_name : name of the calculated variable being computed
    # @param is_adept : whether body is evaluated in the evalCalculatedVarIAdept dispatcher, where a
    # return value may be either a genuine adept::adouble Expression (needs .scalar_value() to store
    # a plain double into the cache; .value() only exists on the leaf Active<double> type, not on
    # compound Expression results such as BinaryOperation) or, when built purely from cache reads
    # (getCalculatedVar) and parameters with no x[]/evalCalculatedVarIAdept term at all, a plain
    # double that must NOT get a .scalar_value() suffix. Detected per return statement below.
    # @return the body with the cache write inserted before each return
    def inject_calc_var_cache_writeback(self, body, var_name, is_adept=False):
        idx = self.dic_calc_var_index[var_name]
        ptrn_return = re.compile(r'^(?P<indent>\s*)return (?P<value>.+);\s*$')
        ptrn_adept_decl = re.compile(r'\badept::adouble\s+(\w+)')
        adept_vars = set(ptrn_adept_decl.findall("".join(body)))
        ptrn_adept_term = re.compile(r'x\[indexOffset|evalCalculatedVarIAdept\(')
        new_body = []
        for line in body:
            match = ptrn_return.match(line)
            if match is not None:
                value = match.group('value')
                is_value_adept = is_adept and (value.strip() in adept_vars or ptrn_adept_term.search(value) is not None)
                value_suffix = ".scalar_value()" if is_value_adept else ""
                new_body.append(match.group('indent') + "setCalculatedVar((this)->getModelManager(), " \
                                 + str(idx) + ", (" + value + ")" + value_suffix + ");\n")
            new_body.append(line)
        return new_body

    ##
    # determine how current_var_name's body should reference target_name in generated code
    # @param self : object pointer
    # @param current_var_name : name of the calculated variable whose body is being generated
    # @param target_name : name of the calculated variable being referenced
    # @return 'cache' (read the calculated variables cache), 'local' (read a local variable
    # already computed earlier in the same cycle block), or 'normal' (regular evalCalculatedVarI call)
    def calc_var_ref_kind(self, current_var_name, target_name):
        if (current_var_name, target_name) in self.reader.calc_var_cycle_back_edges:
            return 'cache'
        membership = self.reader.calc_var_cycle_membership
        if current_var_name in membership and target_name in membership \
           and membership[current_var_name] is membership[target_name]:
            return 'local'
        return 'normal'

    ##
    # prepare the lines that constitues the body for evalCalculatedVars
    # @param self : object pointer
    # @return
    def prepare_for_evalcalculatedvari(self):
        list_omc_functions = self.reader.list_omc_functions
        name_func_to_search = {}
        for func in list_omc_functions:
            name_func_to_search[func.get_name()] = func
        calc_var_2_index = {}
        index = 0
        for var in self.reader.list_calculated_vars:
            calc_var_2_index[var.get_name()] = index
            index += 1
        ptrn_evaluated_var = re.compile(r'\(data->localData(?P<var>\S*)[ ]*\/\*(?P<varName>[ \w\$\.()\[\],]*)\*\/\)[ ]* = [ ]*(?P<rhs>[^;]+);')
        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[\w\$\.()\[\],]*)[ \w\(\),\.]*\*\/')

        var_name_to_src_fct_name = {}
        for eq in self.get_list_eq_syst():
            var_name_to_src_fct_name[eq.get_evaluated_var()] = eq.get_src_fct_name()
        for calc_var, f in self.reader.list_complex_calculated_vars.items():
            var_name_to_src_fct_name[calc_var.get_name()] = f.get_name()

        var_by_name = {var.get_name(): var for var in self.reader.list_calculated_vars}

        # build the C++ body (without the surrounding "if (iCalculatedVar == idx)") for a single
        # calculated variable; references to other calculated variables are resolved via
        # calc_var_ref_kind, so this can be reused unchanged for a cycle's merged block
        def build_var_body(var):
            var_name = var.get_name()
            body_translated = []
            for line in self.reader.dic_calculated_vars_values[var_name]:
                if "throwStreamPrint" in line:
                    with_throw = True
                    break
            for line in self.reader.dic_calculated_vars_values[var_name]:
                if "omc_assert_warning" in line and with_throw:
                    continue
                if "infoStreamPrintWithEquationIndexes" in line:
                    continue
                match = re.search(ptrn_evaluated_var, line)
                function_found = False
                if match is not None:
                    for name in name_func_to_search:
                        if name+"(" in line or name +" (" in line:
                            variables_to_replace = self.find_variables_set_by_omc_function(line, name_func_to_search[name], lambda var_name: True)
                            global_pattern_index = 0
                            (line, dic_var_name_to_temporary_name, global_pattern_index) = self.replace_var_names_by_temporary_and_build_dictionary(line, variables_to_replace, global_pattern_index)
                            for name in dic_var_name_to_temporary_name.keys():
                                body_translated.append("    modelica_real " + dic_var_name_to_temporary_name[name]+ " = 0." + " /* " + name + "*/;\n")
                            function_found = True
                            break
                    if not function_found:
                        line = ptrn_evaluated_var.sub(r'  return \g<3>;', line)
                line_tmp = throw_stream_indexes(line)
                line_tmp = transform_line(line_tmp)
                if var_name in self.dic_calc_var_recursive_deps:
                    for name in self.dic_calc_var_recursive_deps[var_name]:
                        if function_found and var.get_name() == name:
                            line_tmp = line_tmp.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                    "&external_call_tmp /* " + name)
                            continue
                        ref_kind = self.calc_var_ref_kind(var_name, name)
                        if ref_kind == 'cache':
                            # this reference is part of a calculated-variable dependency cycle and has
                            # not been evaluated yet at this point: read the cache instead of
                            # recursively re-evaluating, which would never terminate
                            line_tmp = line_tmp.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                    "getCalculatedVar((this)->getModelManager(), " + str(self.dic_calc_var_index[name]) + ") /* " + name)
                        elif ref_kind == 'local':
                            # same cycle, already evaluated earlier in this same merged block
                            line_tmp = line_tmp.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                    "calculatedVar" + str(self.dic_calc_var_index[name]) + " /* " + name)
                        else:
                            line_tmp = line_tmp.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                    "evalCalculatedVarI(" + str(self.dic_calc_var_index[name]) + ") /* " + name)
                body_translated.append(line_tmp)
                if function_found :
                    body_translated.append("    return " + dic_var_name_to_temporary_name[var.get_name()] +";\n")
            # convert native boolean variables
            convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], body_translated)

            if self.create_additional_relations() and var_name in var_name_to_src_fct_name:
                no_event_nodes = []
                if var_name in self.reader.var_name_to_mixed_residual_vars_types:
                    no_event_nodes = self.reader.var_name_to_mixed_residual_vars_types[var_name].get_no_event()
                src_fct_name = var_name_to_src_fct_name[var_name]
                index_if = 0
                index_relation = 0
                index_relations = self.modes.find_index_relation(src_fct_name)
                for i, line in enumerate(body_translated):
                    is_no_event_node = index_if < len(no_event_nodes) and no_event_nodes[index_if]
                    if (("Greater" in line or "Less" in line) and "relationhysteresis" not in line and not is_no_event_node):
                        if index_relation < len(index_relations):
                            body_translated[i] = self.transform_in_relation(line, index_relations[index_relation])
                            index_relation += 1
                    if "else" in line:
                        index_if += 1
                    if "fmin" in line:
                        index_if += 1
                    if "fmax" in line:
                        index_if += 1
            return body_translated

        handled_cycle_members = set()
        for var in self.reader.list_calculated_vars:
            var_name = var.get_name()
            if var_name in handled_cycle_members:
                continue
            expr = self.reader.dic_calculated_vars_values[var_name]
            index = self.dic_calc_var_index[var_name]

            if type(expr)==list and var_name in self.reader.calc_var_cycle_membership:
                cycle_order = self.reader.calc_var_cycle_membership[var_name]
                handled_cycle_members.update(cycle_order)
                indexes = [self.dic_calc_var_index[n] for n in cycle_order]
                self.list_for_evalcalculatedvari.append("  if (" \
                    + " || ".join("iCalculatedVar == " + str(i) for i in indexes) \
                    + ")  /* " + ", ".join(cycle_order) + " */\n")
                self.list_for_evalcalculatedvari.append("  {\n")
                for i, member_name in enumerate(cycle_order):
                    member_idx = self.dic_calc_var_index[member_name]
                    self.list_for_evalcalculatedvari.append("    modelica_real calculatedVar" + str(member_idx) + " = [&]() {\n")
                    self.list_for_evalcalculatedvari.extend(build_var_body(var_by_name[member_name]))
                    self.list_for_evalcalculatedvari.append("    }();\n")
                    self.list_for_evalcalculatedvari.append("    setCalculatedVar((this)->getModelManager(), " \
                        + str(member_idx) + ", calculatedVar" + str(member_idx) + ");\n")
                    if i < len(cycle_order) - 1:
                        self.list_for_evalcalculatedvari.append("    if (iCalculatedVar == " + str(member_idx) \
                            + ") return calculatedVar" + str(member_idx) + ";\n")
                    else:
                        self.list_for_evalcalculatedvari.append("    return calculatedVar" + str(member_idx) + ";\n")
                self.list_for_evalcalculatedvari.append("  }\n")
            elif type(expr)==list:
                self.list_for_evalcalculatedvari.append("  if (iCalculatedVar == " + str(index)+")  /* "+ var_name + " */\n")
                self.list_for_evalcalculatedvari.extend(build_var_body(var))
            else:
                self.list_for_evalcalculatedvari.append("  if (iCalculatedVar == " + str(index)+")  /* "+ var_name + " */\n")
                match = ptrn_calc_var.findall(expr)
                for name in match:
                    expr = expr.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                    "evalCalculatedVarI(" + str(calc_var_2_index[name]) + ") /* " + name)
                self.list_for_evalcalculatedvari.append("    return "+ expr+";\n")
        self.list_for_evalcalculatedvari.append("  throw DYNError(Error::MODELER, UndefCalculatedVarI, iCalculatedVar);\n")

        for index, line in enumerate(self.list_for_evalcalculatedvari):
            self.list_for_evalcalculatedvari[index] = replace_relation_indexes(line, self.omc_relation_index_2_dynawo_relations_index)

    ##
    # return the list of lines that constitues the body of evalCalculatedVars
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evalcalculatedvari(self):
        return self.list_for_evalcalculatedvari

    ##
    # Sorted indexes of the system variables x[n] read by a translated calculated variable body.
    # Only x[n] outside of /* ... */ comments are variables: a variable name in a comment may itself
    # contain "x[n]" (e.g. "leadLag[1].x[1]").
    # @param body_translated : translated body of the calculated variable
    # @return sorted list of the indexes
    @staticmethod
    def find_direct_var_indexes(body_translated):
        ptrn_vars = re.compile(r'x\[(?P<varId>[0-9]+)\]')
        ptrn_comment = re.compile(r'/\*.*?\*/')
        indexes = set()
        for line in body_translated:
            for val in ptrn_vars.findall(ptrn_comment.sub(' ', line)):
                indexes.add(int(val))
        return sorted(indexes)

    ##
    # Compute the size of the x[]/xd[] vector gathered for each calculated variable (its own direct
    # dependencies plus those of its nested calculated variables)
    # Requires calc_var_direct_indexes (see prepare_for_evalcalculatedvariadept)
    # @param self : object pointer
    # @return map [calculated var name] --> size of its gathered vector
    def compute_recursive_calc_vars_num_deps(self):
        direct_count = {}
        for var_name, indexes in self.calc_var_direct_indexes.items():
            direct_count[var_name] = len(indexes)
        self.calc_var_direct_count = direct_count

        # The offset of a calculated var within the flattened "gathered" x[]/xd[] vector must
        # skip past the *entire* recursive footprint of every calculated var gathered before it
        # (its own direct deps plus everything pulled in by its own nested calc-var deps), not
        # just its own direct dependency count.
        computed_sizes = {}
        def total_size(var_name, visited):
            if var_name in computed_sizes:
                return computed_sizes[var_name]
            if var_name in visited:
                return 0
            visited = visited + [var_name]
            size = direct_count.get(var_name, 0)
            for dep in self.dic_calc_var_recursive_deps.get(var_name, []):
                # only true cycle back-edges ('cache' kind) are read from the stale cache and
                # so consume no x[]/xd[] slots of their own; 'local' kind deps (same cycle, not
                # the back-edge) get a genuine recursive evalCalculatedVarIAdept call and do
                # consume slots, exactly like 'normal' kind (see
                # prepare_for_getindexofvarusedforcalcvari, which gathers the same way)
                if self.calc_var_ref_kind(var_name, dep) == 'cache':
                    continue
                size += total_size(dep, visited)
            computed_sizes[var_name] = size
            return size

        recursive_calc_vars_num_deps = {}
        for var_name in direct_count:
            recursive_calc_vars_num_deps[var_name] = total_size(var_name, [])
        return recursive_calc_vars_num_deps

    ##
    # A temporary filled by a _wrap_vars call is an adept candidate, but if it is only read by functions without
    # adept equivalent (e.g. a function of a record returning a boolean, used as an if condition), it has to stay
    # a standard struct: it is then filled with the values of the adept variables (see replace_adept_functions_in_line)
    # @param self : object pointer
    # @param lines : lines of the body
    # @param adept_tmp : temporaries considered as adept
    # @param functions : function name -> function
    # @return the adept temporaries without those only read by functions without adept equivalent
    def remove_tmp_only_used_by_non_adept_functions(self, lines, adept_tmp, functions):
        tmp_ptrn = re.compile(r'tmp(?P<index>[0-9]+)')
        read_by_adept_func = set()
        read_by_non_adept_func = set()
        for line in lines:
            for func_name, func in functions.items():
                index = line.find(func_name + "(")
                if index == -1:
                    index = line.find(func_name + " (")
                if index == -1:
                    continue
                [call, _] = get_argument(line, index)
                params = call.replace(func_name + "(", "").replace(func_name + " (", "").split(',')
                tmps = set("tmp" + match.group('index') for match in (tmp_ptrn.search(param) for param in params) if match is not None)
                if "_wrap_vars" in func_name:
                    continue  # the temporary is the output of the call
                if is_adept_func(func, self.list_adept_structs):
                    read_by_adept_func |= tmps
                else:
                    read_by_non_adept_func |= tmps
        return [tmp for tmp in adept_tmp if not (tmp in read_by_non_adept_func and tmp not in read_by_adept_func)]

    ##
    # prepare the lines that constitues the body for evalCalculatedVarIAdept
    # @param self : object pointer
    # @return
    def prepare_for_evalcalculatedvariadept(self):
        trans = Transpose(self.reader.auxiliary_vars_to_address_map, self.reader.residual_vars_to_address_map)
        ptrn_vars = re.compile(r'x\[(?P<varId>[0-9]+)\]')
        ptrn_evaluated_var = re.compile(r'\(data->localData(?P<var>\S*)[ ]*\/\*(?P<varName>[ \w\$\.()\[\],]*)\*\/\)[ ]* = [ ]*(?P<rhs>[^;]+);')

        ptrn_calc_var = re.compile(r'SHOULD NOT BE USED - CALCULATED VAR \/\* (?P<varName>[\w\$\.()\[\],]*)[ \w\(\),\.]*\*\/')
        define_methods = {}
        list_omc_functions = self.reader.list_omc_functions
        for func in list_omc_functions:
            define_methods[func.get_name( )] = func
        calc_var_2_index = {}
        index = 0
        for var in self.reader.list_calculated_vars:
            calc_var_2_index[var.get_name()] = index
            index += 1
        defines = self.reader.list_functions_define
        ptrn_define = re.compile(r'[ ]*#define (?P<symbolic>.*)\(.*\)[ ]+(?P<method>.*)\(.*\)')
        ptrn_define_with_cast = re.compile(r'[ ]*#define (?P<symbolic>.*)\(.*\)[ ]+\(\*\(.*\*\)\((?P<method>.*)\(.*\)\)\)')
        for define in defines:
            match = re.search(ptrn_define, define.replace("sizeof(",""))
            match_cast = re.search(ptrn_define_with_cast, define.replace("sizeof(",""))
            if match is not None and match_cast is None:
                define = define.replace(match.group("method"), "@@@@@METHOD@@@@")
                define = define.replace(match.group("symbolic"), "@@@@@SYMBOLIC@@@@")
                corresponding_func = [func for func in list_omc_functions if func.get_name() == match.group("method")]
                if len(corresponding_func) == 1:
                    define_methods[match.group("symbolic")] = corresponding_func[0]


        num_ternary = 0
        index_calc_var = 0
        tmp_ptrn = re.compile(r'tmp(?P<index>[0-9]+)')
        ptrn_complex_tmp = re.compile(r'\s*(?P<type>.*)\s* tmp[0-9]+;')
        ptrn_complex_tmp_assign = re.compile(r'\s*(?P<type>.*)\s* (?P<tmp_assigned>tmp[0-9]+) = (?P<tmp>tmp[0-9]+);')
        ptrn_complex_tmp_assign2 = re.compile(r'\s*(?P<type>.*)\s* (?P<tmp_assigned>tmp[0-9]+).* = .*data->localData\[0\]->realVars.*;')
        used_functions = []
        translated_bodies = []

        var_name_to_src_fct_name = {}
        for eq in self.get_list_eq_syst():
            var_name_to_src_fct_name[eq.get_evaluated_var()] = eq.get_src_fct_name()
        for calc_var, f in self.reader.list_complex_calculated_vars.items():
            var_name_to_src_fct_name[calc_var.get_name()] = f.get_name()

        for var in self.reader.list_calculated_vars:
            body = []
            adept_tmp = []
            if var in self.reader.list_complex_calculated_vars:
                for line in self.reader.dic_calculated_vars_values[var.get_name()]:
                    if "throwStreamPrint" in line:
                        with_throw = True
                        break
                ptrn_tmp_result = re.compile(r'\s*(?P<tmp>tmp[0-9]+)\s*=\s*\w+\s*\(')
                record_tmps = set()
                for line in self.reader.dic_calculated_vars_values[var.get_name()]:
                    match = ptrn_complex_tmp.search(line)
                    if match is not None and match.group('type').strip() in self.list_adept_structs:
                        record_tmps.update("tmp" + index for index in tmp_ptrn.findall(line))
                for line in self.reader.dic_calculated_vars_values[var.get_name()]:
                    for func_name in define_methods:
                        if (func_name + "(" in line or func_name + " (" in line):
                            func = define_methods[func_name]
                            if not is_adept_func(func, self.list_adept_structs) : continue
                            index = line.find(func_name + "(", 0, len(line))
                            if index == -1:
                                index = line.find(func_name + " (", 0, len(line))
                            if index != -1:
                                [call, end_pos] = get_argument(line, index)
                                split_call = call.replace(func.get_name() + "(","").replace(func.get_name() + " (","").split(',')
                                for param in split_call:
                                    match = tmp_ptrn.search(param)
                                    if match is not None and "tmp" + match.group('index') not in adept_tmp:
                                        adept_tmp.append("tmp" + match.group('index'))
                                # record returned by the function
                                match = ptrn_tmp_result.match(line)
                                if match is not None and match.group('tmp') in record_tmps and match.group('tmp') not in adept_tmp:
                                    adept_tmp.append(match.group('tmp'))
                modif = True
                while modif:
                    modif = False
                    for line in self.reader.dic_calculated_vars_values[var.get_name()]:
                        match = ptrn_complex_tmp_assign.search(line)
                        if match is not None and match.group('tmp') in adept_tmp and match.group('tmp_assigned') not in adept_tmp:
                            modif = True
                            adept_tmp.append(match.group('tmp_assigned'))
                        match = ptrn_complex_tmp_assign2.search(line)
                        if match is not None and match.group('tmp_assigned') not in adept_tmp:
                            modif = True
                            adept_tmp.append(match.group('tmp_assigned'))
                adept_tmp = self.remove_tmp_only_used_by_non_adept_functions(self.reader.dic_calculated_vars_values[var.get_name()], \
                                                                             adept_tmp, define_methods)

                for line in self.reader.dic_calculated_vars_values[var.get_name()]:
                    if "omc_assert_warning" in line and with_throw:
                        continue
                    if "infoStreamPrintWithEquationIndexes" in line:
                        continue
                    line = throw_stream_indexes(line)
                    function_found = False
                    for func_name in define_methods:
                        if (func_name + "(" in line or func_name + " (" in line):
                            variables_to_replace = self.find_variables_set_by_omc_function(line, define_methods[func_name], lambda var_name: True)
                            global_pattern_index = 0
                            (line, dic_var_name_to_temporary_name, global_pattern_index) = self.replace_var_names_by_temporary_and_build_dictionary(line, variables_to_replace, global_pattern_index)
                            for name in dic_var_name_to_temporary_name.keys():
                                body.append("    adept::adouble " + dic_var_name_to_temporary_name[name]+ " = 0." + " /* " + name + "*/;\n")
                            function_found = True
                    if not function_found:
                        line = ptrn_evaluated_var.sub(r'  return \g<3>;', line)
                    match = ptrn_complex_tmp.search(line)
                    if match is not None:
                        for tmp in adept_tmp:
                            if tmp in line and match.group('type') in self.list_adept_structs:
                                line = line.replace(match.group('type'), match.group('type')+"_adept")
                    for func_name in define_methods:
                        func = define_methods[func_name]
                        if (func_name + "(" in line or func_name + " (" in line):
                            if is_adept_func(func, self.list_adept_structs):
                                used_functions.append(func)
                    line = replace_combi_table_jacobian_adept(line)
                    line = self.replace_adept_functions_in_line(line, adept_tmp)
                    body.append(transform_line_adept(line))
                    if function_found and var.get_name() in dic_var_name_to_temporary_name:
                        body.append("    return " + dic_var_name_to_temporary_name[var.get_name()] +";\n")
            else:
                expr = self.reader.dic_calculated_vars_values[var.get_name()]
                match = ptrn_calc_var.findall(expr)
                for name in match:
                    expr = expr.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name, \
                                                        "evalCalculatedVarI(" + str(calc_var_2_index[name]) + ") /* " + name)
                body.append("     return " + expr +";")
            trans.set_txt_list(body)
            body_translated = trans.translate()

            # transformation of ternary operators:
            body_to_transform = False
            for line in body_translated:
                if "?" in line:
                    body_to_transform = True
                    break

            if body_to_transform:
                body_translated = transform_ternary_operator(body_translated,num_ternary)
                num_ternary += 1

            # convert native boolean variables
            convert_booleans_body ([item.get_name() for item in self.list_all_bool_items], body_translated)

            if self.create_additional_relations() and var.get_name() in var_name_to_src_fct_name:
                no_event_nodes = []
                if var.get_name() in self.reader.var_name_to_mixed_residual_vars_types:
                    no_event_nodes = self.reader.var_name_to_mixed_residual_vars_types[var.get_name()].get_no_event()
                src_fct_name = var_name_to_src_fct_name[var.get_name()]
                index_if = 0
                index_relation = 0
                index_relations = self.modes.find_index_relation(src_fct_name)
                for i, line in enumerate(body_translated):
                    is_no_event_node = index_if < len(no_event_nodes) and no_event_nodes[index_if]
                    if (("Greater" in line or "Less" in line) and "relationhysteresis" not in line and not is_no_event_node):
                        if index_relation < len(index_relations):
                            body_translated[i] = self.transform_in_relation(line, index_relations[index_relation])
                            index_relation += 1
                    if "else" in line:
                        index_if += 1
                    if "fmin" in line:
                        index_if += 1
                    if "fmax" in line:
                        index_if += 1

            translated_bodies.append((var, body_translated))

        # The system variables read by each calculated variable are taken from its translated body,
        # the very code that reads them: getIndexesOfVariablesUsedForCalculatedVarI, the offsets of the
        # nested calls and the x[indexOffset + k] positions then all agree by construction (the
        # *_info.json "uses" may miss some of them, e.g. for an algorithm calling a function on records)
        self.calc_var_direct_indexes = {}
        for var, body_translated in translated_bodies:
            self.calc_var_direct_indexes[var.get_name()] = self.find_direct_var_indexes(body_translated)
        recursive_calc_vars_num_deps = self.compute_recursive_calc_vars_num_deps()

        for var, body_translated in translated_bodies:
            calc_var_to_offset = {}
            if var.get_name() in self.dic_calc_var_recursive_deps:
                # The gathered x[]/xd[] vector for this var is laid out as:
                # [var's own direct deps] [dep0's full recursive subtree] [dep1's full recursive subtree] ...
                # so dep0 starts right after var's own direct deps, and each following dep starts
                # right after the *entire* subtree of the previous one (not just its own direct part).
                offset = self.calc_var_direct_count.get(var.get_name(), 0)
                for name in self.dic_calc_var_recursive_deps[var.get_name()]:
                    calc_var_to_offset[name] = offset
                    # only true back-edges ('cache' kind) are read via getCalculatedVar instead
                    # of gathered into x[]/xd[] (see prepare_for_getindexofvarusedforcalcvari),
                    # so only they must not consume any offset space
                    if self.calc_var_ref_kind(var.get_name(), name) != 'cache':
                        offset += recursive_calc_vars_num_deps.get(name, 0)
            body = []
            # Only x[n] outside of /* ... */ comments are variables: a variable name in a comment may
            # itself contain "x[n]" (e.g. "leadLag[1].x[1]"), which must neither be counted as a
            # dependency (it would shift the position of every following one) nor be rewritten.
            ptrn_comment = re.compile(r'/\*.*?\*/')
            def remap_x_outside_comments(text, position):
                parts = []
                last = 0
                for comment in ptrn_comment.finditer(text):
                    parts.append(ptrn_vars.sub(lambda m: "x[indexOffset +" + str(position[int(m.group('varId'))]) + "]", text[last:comment.start()]))
                    parts.append(comment.group(0))
                    last = comment.end()
                parts.append(ptrn_vars.sub(lambda m: "x[indexOffset +" + str(position[int(m.group('varId'))]) + "]", text[last:]))
                return "".join(parts)
            for line in body_translated:
                assert("xd[" not in line)
            sorted_indexes = self.calc_var_direct_indexes[var.get_name()]
            position_of_index = {val: pos for pos, val in enumerate(sorted_indexes)}
            ptrn_adept_relation_condition = re.compile(r'(Greater|Less|GreaterEq|LessEq)<adept::adouble>\(')
            # tmps declared as adept::adouble are adept operands too: a comparison using them must keep the
            # explicit adept template (an adept expression compared to a double cannot be deduced)
            adept_tmps = set(re.findall(r'\badept::adouble\s+(tmp[0-9]+)\s*;', "".join(body_translated)))
            ptrn_tmp = re.compile(r'\b(tmp[0-9]+)\b')
            ptrn_record_filled = re.compile(r'\s*(?:\w+_wrap_vars\s*\(\s*(?P<tmp1>tmp[0-9]+)\s*,|(?P<tmp2>tmp[0-9]+)\._\w+\s*=)')
            non_adept_records = set()
            for line in body_translated:
                match = ptrn_complex_tmp.match(line)
                if match is not None and match.group('type').strip() in self.list_adept_structs:
                    non_adept_records.update("tmp" + index for index in tmp_ptrn.findall(line))
            for line in body_translated:
                line = remap_x_outside_comments(line, position_of_index)
                uses_adept_operand = "x[indexOffset" in line or "evalCalculatedVarIAdept(" in line \
                    or any(tmp in adept_tmps for tmp in ptrn_tmp.findall(line.split("=", 1)[-1]))
                is_relation_condition_line = ptrn_adept_relation_condition.search(line) is not None and not uses_adept_operand
                if is_relation_condition_line:
                    line = ptrn_adept_relation_condition.sub(r'\1(', line)
                # Same classification used everywhere else in this function (is_adept_func):
                # if the line calls a function with no adept equivalent (delayImpl, the "NoDer"
                # table lookups, event_floor/ceil, ...), a calc-var used as its argument must
                # stay a plain double, never adept::adouble.
                is_non_adept_func_call = any(
                    (func_name + "(" in line or func_name + " (" in line) and not is_adept_func(define_methods[func_name], self.list_adept_structs)
                    for func_name in define_methods)
                # a record that is not an adept one is filled with values
                match = ptrn_record_filled.match(line)
                if match is not None and (match.group('tmp1') or match.group('tmp2')) in non_adept_records:
                    is_non_adept_func_call = True
                if var.get_name() in self.dic_calc_var_recursive_deps:
                    for name in self.dic_calc_var_recursive_deps[var.get_name()]:
                        offset = 0
                        if name in calc_var_to_offset:
                            offset = calc_var_to_offset[name]
                        # names inside comments are no longer rewritten (see remap_x_outside_comments)
                        name_to_use = name
                        if self.calc_var_ref_kind(var.get_name(), name) == 'cache':
                            # this reference is the back-edge that was cut to break a calculated-
                            # variable dependency cycle: the target isn't computed yet at this point
                            # (computing it would recurse back into this same var), so it can only be
                            # read from the stale cache, as a plain double (not wrapped in
                            # adept::adouble) since some callers (e.g. delayImpl) require an actual
                            # double argument, not an Adept expression; see
                            # inject_calc_var_cache_writeback for how the return value's type (plain
                            # double vs Adept Expression) is detected. Every member's own value is
                            # written back to that same cache below so it stays as fresh as possible.
                            line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name_to_use, \
                                "getCalculatedVar((this)->getModelManager(), " + str(self.dic_calc_var_index[name]) + ") /* " + name)
                        elif is_relation_condition_line or is_non_adept_func_call:
                            line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name_to_use, \
                                "evalCalculatedVarI(" + str(self.dic_calc_var_index[name]) + ") /* " + name)
                        else:
                            line = line.replace("SHOULD NOT BE USED - CALCULATED VAR /* " + name_to_use, \
                                "evalCalculatedVarIAdept(" + str(self.dic_calc_var_index[name]) + ", indexOffset + " + str(offset) +", x, xd) /* " + name)
                # an adept value cannot be cast to a double (same treatment as "(modelica_real)x" in Transpose.translate)
                line = line.replace("(modelica_real)(evalCalculatedVarIAdept(", "(evalCalculatedVarIAdept(")
                body.append(line)

            if var.get_name() in self.reader.calc_var_cycle_membership:
                body = self.inject_calc_var_cache_writeback(body, var.get_name(), is_adept=True)

            self.list_for_evalcalculatedvariadept.append("  if (iCalculatedVar == " + str(index_calc_var)+")  /* "+ var.get_name() + " */\n")
            self.list_for_evalcalculatedvariadept.extend(body)
            index_calc_var += 1

            self.list_for_evalcalculatedvariadept.append("\n\n")
        self.list_for_evalcalculatedvariadept.append("  throw DYNError(Error::MODELER, UndefCalculatedVarI, iCalculatedVar);\n")

        for index, line in enumerate(self.list_for_evalcalculatedvariadept):
            self.list_for_evalcalculatedvariadept[index] = replace_relation_indexes(line, self.omc_relation_index_2_dynawo_relations_index)

        self.prepare_for_evalfadept_external_call(used_functions)


    ##
    # return the list of lines that constitues the body of evalCalculatedVarIAdept
    # @param self : object pointer
    # @return list of lines
    def get_list_for_evalcalculatedvariadept(self):
        return self.list_for_evalcalculatedvariadept

    ##
    # prepare the lines that constitues the body for getIndexesOfVariablesUsedForCalculatedVarI
    # @param self : object pointer
    # @return
    def prepare_for_getindexofvarusedforcalcvari(self):
        index = 0
        for var in self.reader.list_calculated_vars:
            var_name = var.get_name()
            # same direct indexes, in the same (sorted) order, as the x[indexOffset + k] read by
            # evalCalculatedVarIAdept (see prepare_for_evalcalculatedvariadept)
            list_of_indexes = self.calc_var_direct_indexes.get(var_name, [])
            if len(list_of_indexes) > 0 or var_name in self.dic_calc_var_recursive_deps:
                self.list_for_getindexofvarusedforcalcvari.append("  if (iCalculatedVar == " + str(index)+")  /* "+ var.get_name() + " */ {\n")
                for dependency_index in list_of_indexes:
                    self.list_for_getindexofvarusedforcalcvari.append("    indexes.push_back(" + str(dependency_index) + ");\n")
                if var_name in self.dic_calc_var_recursive_deps:
                    for name in self.dic_calc_var_recursive_deps[var_name]:
                        if self.calc_var_ref_kind(var_name, name) == 'cache':
                            # this dependency is the back-edge cut to break a calculated-variable
                            # dependency cycle: it's resolved via the calculated variables cache (a
                            # plain, non-differentiable double), not through a live adept chain, so
                            # its own x[]/xd[] indexes are not part of this variable's gather set;
                            # recursing into it would never terminate anyway
                            continue
                        self.list_for_getindexofvarusedforcalcvari.append("    getIndexesOfVariablesUsedForCalculatedVarI(" + str(self.dic_calc_var_index[name])+ ", indexes);\n")
                self.list_for_getindexofvarusedforcalcvari.append("  }\n")
            index+=1


    ##
    # return the list of lines that constitues the body of getIndexesOfVariablesUsedForCalculatedVarI
    # @param self : object pointer
    # @return list of lines
    def get_list_for_getindexofvarusedforcalcvari(self):
        return self.list_for_getindexofvarusedforcalcvari

    ##
    # returns the lines that constitues the defines for literal constants
    # @param self : object pointer
    # @return list of lines
    def get_list_for_literalconstants(self):
        return self.list_for_literalconstants


   ##
   # returns the lines that constitues the body of initializeDataStruc
   # @param self : object pointer
   # @return list of lines
    def get_list_for_initializedatastruc(self):
        ptrn_tmp_vars_index = re.compile(r'jacobian->tmpVars\[([0-9]+)\]')
        nb_tmp_vars = 0
        for f in self.reader.list_func_12jac_c:
            for line in f.get_body():
                for match in ptrn_tmp_vars_index.finditer(line):
                    nb_tmp_vars = max(nb_tmp_vars, int(match.group(1)) + 1)

        body="""
  dataStructInitialized_ = true;
  data->localData = (SIMULATION_DATA**) calloc(1, sizeof(SIMULATION_DATA*));
  data->localData[0] = (SIMULATION_DATA*) calloc(1, sizeof(SIMULATION_DATA));

  // buffer for all variables
  int nb;
  nb = (data->modelData->nVariablesReal > 0) ? data->modelData->nVariablesReal : 0;
  data->simulationInfo->realVarsPre = (modelica_real*)calloc(nb, sizeof(modelica_real));
  jacobian->seedVars = (modelica_real*) calloc(nb, sizeof(modelica_real));
  jacobian->tmpVars = (modelica_real*) calloc(nb > """ + str(nb_tmp_vars) + """ ? nb : """ + str(nb_tmp_vars) + """, sizeof(modelica_real));

  nb = (data->modelData->nStates > 0) ? data->modelData->nStates  : 0;
  data->simulationInfo->derivativesVarsPre = (modelica_real*)calloc(nb, sizeof(modelica_real));

  nb = (data->modelData->nDiscreteReal >0) ? data->modelData->nDiscreteReal : 0;
  data->simulationInfo->discreteVarsPre = (modelica_real*)calloc(nb, sizeof(modelica_real));

  nb = (data->modelData->nVariablesBoolean > 0) ? data->modelData->nVariablesBoolean : 0;
  data->localData[0]->booleanVars = (modelica_boolean*) calloc(nb, sizeof(modelica_boolean));
  data->simulationInfo->booleanVarsPre = (modelica_boolean*)calloc(nb, sizeof(modelica_boolean));

  nb = (data->modelData->nVariablesInteger > 0) ? data->modelData->nVariablesInteger : 0;
  data->simulationInfo->integerDoubleVarsPre = (modelica_real*) calloc(nb, sizeof(modelica_real));

  nb = (data->modelData->nExtObjs > 0) ? data->modelData->nExtObjs : 0;
  data->simulationInfo->extObjs = (void**) calloc(nb, sizeof(void*));


  // buffer for all parameters values
  nb = (data->modelData->nParametersReal > 0) ? data->modelData->nParametersReal : 0;
  data->simulationInfo->realParameter = (modelica_real*) calloc(nb, sizeof(modelica_real));

  nb = (data->modelData->nParametersBoolean > 0) ? data->modelData->nParametersBoolean : 0;
  data->simulationInfo->booleanParameter = (modelica_boolean*) calloc(nb, sizeof(modelica_boolean));

  nb = (data->modelData->nParametersInteger > 0) ? data->modelData->nParametersInteger : 0;
  data->simulationInfo->integerParameter = (modelica_integer*) calloc(nb, sizeof(modelica_integer));

  nb = (data->modelData->nParametersString > 0) ? data->modelData->nParametersString : 0;
  data->simulationInfo->stringParameter = (modelica_string*) calloc(nb, sizeof(modelica_string));

  // buffer for DAE mode data structures
  nb = (data->simulationInfo->daeModeData->nResidualVars > 0) ? data->simulationInfo->daeModeData->nResidualVars : 0;
  data->simulationInfo->daeModeData->residualVars = (modelica_real*) calloc(nb, sizeof(modelica_real));

  nb = (data->simulationInfo->daeModeData->nAuxiliaryVars > 0) ? data->simulationInfo->daeModeData->nAuxiliaryVars : 0;
  data->simulationInfo->daeModeData->auxiliaryVars = (modelica_real*) calloc(nb, sizeof(modelica_real));

  for (unsigned i = 0; i < data->simulationInfo->daeModeData->nAuxiliaryVars; ++i)
    data->simulationInfo->daeModeData->auxiliaryVars[i] = 0;
  for (unsigned i = 0; i < data->simulationInfo->daeModeData->nResidualVars; ++i)
    data->simulationInfo->daeModeData->residualVars[i] = 0;

  // buffer for all relation values
  nb = (data->modelData->nRelations > 0) ? data->modelData->nRelations : 0;
  data->simulationInfo->relations = (modelica_boolean*) calloc(nb, sizeof(modelica_boolean));
  data->simulationInfo->relationsPre = (modelica_boolean*) calloc(nb, sizeof(modelica_boolean));

  // buffer for mathematical events
  data->simulationInfo->mathEventsValuePre = (modelica_real*) calloc(data->modelData->nMathEvents, sizeof(modelica_real));

  data->simulationInfo->discreteCall = 0;
 """
        lines = body.split('\n')
        content = []
        for line in lines:
            content.append(line+'\n')
        return content

    ##
    # returns the lines that constitues the body of deInitializeDataStruc
    # @param self : object pointer
    # @return list of lines
    def get_list_for_deinitializedatastruc(self):
        body="""
  if(! dataStructInitialized_)
    return;

  dataStructInitialized_ = false;
  free(data->localData[0]->booleanVars);
  free(data->localData[0]);
  free(data->localData);
  // buffer for all variable pre values
  free(data->simulationInfo->derivativesVarsPre);
  free(data->simulationInfo->realVarsPre);
  free(data->simulationInfo->booleanVarsPre);
  free(data->simulationInfo->integerDoubleVarsPre);
  free(data->simulationInfo->discreteVarsPre);
"""
        index = 0
        for ext_obj in self.reader.external_objects:
            if "ExternalCombiTable1D" in str(ext_obj.get_start_text()):
                body += """
  omc_Modelica_Blocks_Types_ExternalCombiTable1D_destructor(data->simulationInfo->extObjs["""+str(index)+"""]);
"""
            if "ExternalCombiTable2D" in str(ext_obj.get_start_text()):
                body += """
  omc_Modelica_Blocks_Types_ExternalCombiTable2D_destructor(data->simulationInfo->extObjs["""+str(index)+"""]);
"""
            if "ExternalCombiTimeTable" in str(ext_obj.get_start_text()):
                body += """
  omc_Modelica_Blocks_Types_ExternalCombiTimeTable_destructor(data->simulationInfo->extObjs["""+str(index)+"""]);
"""
            index+=1
        if (len(self.reader.external_objects) > 0):
            body += """
  free(data->simulationInfo->extObjs);
"""
        body += """
  // buffer for all parameters values
  free(data->simulationInfo->realParameter);
  free(data->simulationInfo->booleanParameter);
  free(data->simulationInfo->integerParameter);
  free(data->simulationInfo->stringParameter);
  // buffer for DAE mode data structures
  free(data->simulationInfo->daeModeData->residualVars);
  free(data->simulationInfo->daeModeData->auxiliaryVars);
  free(data->simulationInfo->daeModeData);
  // buffer for all relation values
  free(data->simulationInfo->relations);
  free(data->simulationInfo->relationsPre);
  free(data->simulationInfo->mathEventsValuePre);
  free(data->simulationInfo);
  free(data->modelData);
"""
        lines = body.split('\n')
        content = []
        for line in lines:
            content.append(line+'\n')
        return content

    ##
    # returns the lines that defines warnings/assert
    # @param self : object pointer
    # @return list of lines
    def get_list_for_warnings (self):
        return self.list_for_warnings

    ##
    # returns the lines that defines warnings/assert
    # @param self : object pointer
    # @return list of lines
    def get_list_for_parameters_warnings (self):
        return self.list_for_parameters_warnings

    ##
    # Prepare all the data stored in dataContainer in list of lines to be printed
    # @param self : object pointer
    # @return
    def prepare_for_print(self):
        # Concern the filling of the _definition.h file
        # To do first, because modifies some variables (Boolean -> real discrete)
        self.prepare_for_definitions_for_h()

        # Concern the filling of the C file
        self.prepare_for_externalcalls()
        self.prepare_for_externalcalls_header()
        self.prepare_for_setf()
        self.prepare_for_evalmode()
        self.prepare_for_setz()
        self.prepare_for_collectsilentz()
        self.prepare_for_setg()
        self.prepare_for_setg_equations()
        self.prepare_for_sety0()
        self.prepare_for_callcustomparametersconstructors()
        self.prepare_for_initrpar()
        self.prepare_for_setupdatastruc()
        self.prepare_for_evalstaticytype()
        self.prepare_for_evaldynamictype()
        self.prepare_for_evalstaticftype()
        self.prepare_for_evaldynamicftype()
        self.prepare_for_defelem()
        self.prepare_for_setsharedparamsdefaultvalue()
        self.prepare_for_setparams()
        self.prepare_for_evalfadept()
        self.prepare_for_setvariables()
        self.prepare_for_defineparameters()
        self.prepare_for_evaljt()
        self.prepare_for_evaljacobiancolumn()
        self.prepare_for_literalconstants()
        self.prepare_for_evalcalculatedvars()
        self.prepare_for_evalcalculatedvari()
        self.prepare_for_evalcalculatedvariadept()
        self.prepare_for_getindexofvarusedforcalcvari()
