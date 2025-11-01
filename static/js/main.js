document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('uploadForm');
    const resultDiv = document.getElementById('result');
    const pdfViewer = document.getElementById('pdfViewer');
    const pdfFrame = document.getElementById('pdfFrame');
    const submitButton = form.querySelector('button[type="submit"]');
    let originalButtonText = submitButton.innerHTML;

    function setLoading(isLoading) {
        if (isLoading) {
            submitButton.disabled = true;
            submitButton.innerHTML = `
                <svg class="animate-spin -ml-1 mr-2 h-4 w-4 text-white inline" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Processing...
            `;
        } else {
            submitButton.disabled = false;
            submitButton.innerHTML = originalButtonText;
        }
    }

    function showError(message) {
        const errorDiv = document.createElement('div');
        errorDiv.className = 'bg-red-100 border-l-4 border-red-500 text-red-700 p-4 mb-4';
        errorDiv.innerHTML = `<p>${message}</p>`;
        
        const existingError = form.querySelector('.error-message');
        if (existingError) {
            existingError.remove();
        }
        
        errorDiv.classList.add('error-message');
        form.insertBefore(errorDiv, form.firstChild);
        
        setTimeout(() => {
            errorDiv.remove();
        }, 5000);
    }

    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const fileInput = document.getElementById('resumeFile');
        if (!fileInput.files.length) {
            showError('Please select a file to upload');
            return;
        }

        const file = fileInput.files[0];
        if (file.size > 5 * 1024 * 1024) { 
            showError('File size should be less than 5MB');
            return;
        }

        const formData = new FormData();
        formData.append('file', file);

        try {
            setLoading(true);
            
            const response = await fetch('/api/upload/', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.detail || 'Failed to process the file');
            }

            displayResults(data.extracted_data);
            
            const fileURL = URL.createObjectURL(file);
            pdfFrame.onload = () => URL.revokeObjectURL(fileURL); // Clean up
            pdfFrame.src = fileURL;
            pdfViewer.classList.remove('hidden');
            
            resultDiv.scrollIntoView({ behavior: 'smooth' });
            
        } catch (error) {
            console.error('Error:', error);
            showError(error.message || 'An error occurred while processing your request');
        } finally {
            setLoading(false);
        }
    });

    function displayResults(data) {
        if (!data) {
            showError('No data extracted from the resume');
            return;
        }

        const personalInfoDiv = document.getElementById('personalInfo');
        personalInfoDiv.innerHTML = `
            <div class="space-y-2">
                <p class="flex items-start">
                    <span class="font-medium w-24">Name:</span>
                    <span>${data.name || 'Not found'}</span>
                </p>
                <p class="flex items-start">
                    <span class="font-medium w-24">College:</span>
                    <span>${data.college || 'Not found'}</span>
                </p>
                <p class="flex items-start">
                    <span class="font-medium w-24">Contact:</span>
                    <span>${data.contact || 'Not found'}</span>
                </p>
            </div>
        `;

        const projectsInfoDiv = document.getElementById('projectsInfo');
        
        let projectsHtml = '';
        if (data.projects && data.projects.length) {
            projectsHtml = `
                <div class="mb-6">
                    <h4 class="font-medium text-lg mb-2 text-gray-800">Projects</h4>
                    <ul class="space-y-2">
                        ${data.projects.map(p => `
                            <li class="flex items-start">
                                <span class="text-blue-500 mr-2 mt-1">•</span>
                                <span>${p}</span>
                            </li>
                        `).join('')}
                    </ul>
                </div>`;
        }

        let achievementsHtml = '';
        if (data.achievements && data.achievements.length) {
            achievementsHtml = `
                <div>
                    <h4 class="font-medium text-lg mb-2 text-gray-800">Achievements</h4>
                    <ul class="space-y-2">
                        ${data.achievements.map(a => `
                            <li class="flex items-start">
                                <span class="text-green-500 mr-2 mt-1">•</span>
                                <span>${a}</span>
                            </li>
                        `).join('')}
                    </ul>
                </div>`;
        }

        projectsInfoDiv.innerHTML = projectsHtml + achievementsHtml;
        
        resultDiv.classList.remove('hidden');
        resultDiv.classList.add('animate-fadeIn');
    }
    
    const dropArea = document.querySelector('.file-upload-area');
    if (dropArea) {
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            dropArea.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) {
            e.preventDefault();
            e.stopPropagation();
        }

        ['dragenter', 'dragover'].forEach(eventName => {
            dropArea.addEventListener(eventName, highlight, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropArea.addEventListener(eventName, unhighlight, false);
        });

        function highlight() {
            dropArea.classList.add('border-blue-500', 'bg-blue-50');
        }

        function unhighlight() {
            dropArea.classList.remove('border-blue-500', 'bg-blue-50');
        }

        dropArea.addEventListener('drop', handleDrop, false);

        function handleDrop(e) {
            const dt = e.dataTransfer;
            const files = dt.files;
            const fileInput = document.getElementById('resumeFile');
            fileInput.files = files;
            
            const event = new Event('change');
            fileInput.dispatchEvent(event);
        }
    }
    
    const fileInput = document.getElementById('resumeFile');
    if (fileInput) {
        fileInput.addEventListener('change', function() {
            const fileName = this.files[0] ? this.files[0].name : 'No file chosen';
            const fileLabel = document.querySelector('.file-label');
            if (fileLabel) {
                fileLabel.textContent = fileName;
            }
        });
    }
});
