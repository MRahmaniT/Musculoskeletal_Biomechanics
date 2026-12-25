function archive = package_submission(studentID, outputDir)
% Assemble the standalone course submission after analysis and XeLaTeX.
root = fileparts(fileparts(mfilename('fullpath')));
if nargin < 2, outputDir = fullfile(root,'..'); end
studentID = char(string(studentID));
assert(~isempty(regexp(studentID,'^\d+$','once')),'Pass a numeric student ID.');
pdf = 'HW02_Muscle_Synergies_Report.pdf';
files = ["README.md","run_hw02.m","src","data/raw/P.mat","report/HomeWorkTemplate.sty", ...
    "report/student.tex","report/assets/Sharif_logo.png","report/HW02_Muscle_Synergies_Report.tex", ...
    "results/course"];
result = fullfile(root,'results','course');
test_outputs(result);
assert(isfile(fullfile(root,'report',pdf)), 'Build the PDF report first.');
staging = tempname;
mkdir(staging);
cleanup = onCleanup(@() rmdir(staging,'s'));
for k = 1:numel(files)
    source = fullfile(root,files(k));
    target = fullfile(staging,files(k));
    if ~isfolder(fileparts(target)), mkdir(fileparts(target)); end
    copyfile(source,target);
end
copyfile(fullfile(root,'report',pdf),fullfile(staging,pdf));
% Keep Finder metadata out of the submission archive.
metadata = dir(fullfile(staging,'**','.DS_Store'));
for n = 1:numel(metadata)
    delete(fullfile(metadata(n).folder,metadata(n).name));
end
if ~isfolder(outputDir), mkdir(outputDir); end
archive = fullfile(outputDir,sprintf('MSB-HW2-%s.zip',studentID));
entries = dir(staging);
zip(archive,{entries(~ismember({entries.name},{'.','..'})).name},staging);
fprintf('Submission saved to %s\n',archive);
end
