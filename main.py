from bs4 import BeautifulSoup
import requests
import os
import sys
import glob

# stolen from https://www.geeksforgeeks.org/python/how-to-download-an-image-from-a-url-in-python/
def download_file(file_url, directory):
     try:
         response = requests.get(file_url)
         response.raise_for_status()  # Check for request errors
         file_name = os.path.basename(file_url)
         file_path = os.path.join(directory, file_name)
         with open(file_path, 'wb') as file:
             file.write(response.content)
         print(f"Downloaded: {file_url}")
     except requests.RequestException as e:
         print(f"Error downloading {file_url}: {e}")

def getPageCount (usernumber):
    url = "https://dad.gallery/users/" + str(usernumber) + "/submissions"
    response = requests.get(url)
    html_content = response.text
    soup = BeautifulSoup(html_content, 'html.parser')

    pagenav = soup.find('a', {"class": "next_page"})
    if (pagenav == None):
        pagecount = 1
    else:
        pagecount = int(str(pagenav.previous_sibling.previous_sibling.contents)[2:-2])
    return pagecount

def getUsername (usernumber):
    url = "https://dad.gallery/users/" + str(usernumber)
    response = requests.get(url)
    html_content = response.text
    soup = BeautifulSoup(html_content, 'html.parser')

    try:
        avatarurl = soup.find('span', {"class": "fullSizeAvatar"}).img['src']
        #print(avatarurl + "\n")
    except:
        print("User not found. Exiting.")
        exit(0)
    ind = str(avatarurl).find("users/")
    ind2 = str(avatarurl).find("/avatar")

    return str(avatarurl)[ind+6:ind2]

def downloadPage (username, usernumber, pagenumber, forceFlag, overwrite):
    url = "https://dad.gallery/users/" + str(usernumber) + "/submissions?page="
    response = requests.get(url+str(pagenumber))
    html_content = response.text

    # Save page listing, unnecessary
    #with open('archive/' + username + '/files/page' + str(pagenumber) + '.html', 'w', encoding='utf-8') as file:
    #    file.write(html_content)
    #    file.close()

    soup = BeautifulSoup(html_content, 'html.parser')

    # note: cannot manipulate thumbnail links due to content filter thumbnails
    for img in soup.find_all('img', {"class": "submissionThumbnail"}):
        subNumber = img['data-details'][13:]

        # This script runs newest submission to oldest.
        # I'm going to assume that if you hit a repeat file,
        # you have them all and we're not going to waste our time with the rest.
        # Will not exit the program if a repeat submission is found and the
        # force option was used and will overwrite with the overwrite option
        if (glob.glob("archive/" + username + '/files/' + subNumber + ".html")):
            if (overwrite):
                print("Repeat submission " + subNumber + ". Overwriting.")
                downloadSub(username, usernumber, subNumber)
            elif (forceFlag):
                print("Repeat submission " + subNumber + ". Skipping.")
            else:
                print("Repeat submission " + subNumber + ". Exiting.")
                return -1
        else:
            downloadSub(username, usernumber, subNumber)


def downloadSub (username, usernumber, subNumber):
    suburl = "https://dad.gallery/submissions/" + subNumber

    response = requests.get(suburl)
    html_content = response.text
    #with open('archive/' + username + '/files/sub' + subNumber + '.html', 'w', encoding='utf-8') as subfile:
    #    subfile.write(html_content)

    subSoup = BeautifulSoup(html_content, 'html.parser')

    userCard = subSoup.find(attrs={'class':'col-lg-2'}).find(attrs={'class':'card-body'})
    i = str(userCard.contents).find("Content Level: ")
    rating = str(userCard.contents)[i+15]

    imageLoc = "img/"
    if (rating[0] == 'E'):
        imageLoc = imageLoc + 'explicit/'
    subImg = subSoup.find(id="submissionImage").get('src')
    i = str(subImg).find(subNumber)
    filename = str(subImg)[i+len(subNumber)+1:]
    imageLoc = imageLoc + subNumber + '_' + filename

    imgData = requests.get(subImg).content
    imageFile = open('archive/' + username + "/" + imageLoc, 'wb')
    imageFile.write(imgData)
    imageFile.close()
    print(imageLoc + " saved.")

    # create cleaned version of the submission page for browsing
    html = '<head><link rel="stylesheet" href="../../../style.css"></head><body></body>'
    cleanSoup = BeautifulSoup(html, "html.parser")

    user = subSoup.find("div", class_="col-lg-2")
    user.find("div", class_="avatarWithName").decompose()
    user.find("a", attrs={"href": "/submissions"}).decompose()
    user.find("br").decompose()

    content = subSoup.find("div", class_="col-lg-10")
    content.find("div", class_="row").decompose()
    content.find_all("div", "card")[1].decompose()

    cleanSoup.append(user)
    cleanSoup.append(content)

    # links will be broken so I'm removing them
    cleanSoup.find("script").decompose();
    for a in cleanSoup.find_all("a"):
        a.unwrap()

    # wrap sub image in link to file and swap to relative image link
    imageLoc = '../' + imageLoc
    subImage = cleanSoup.find(id="submissionImage")
    linkWrap = cleanSoup.new_tag("a", href=imageLoc)
    subImage.wrap(linkWrap)
    subImage["src"] = imageLoc

    with open('archive/' + username + '/files/' + subNumber + ".html", "wb") as cleanSub:
        cleanSub.write(cleanSoup.prettify("utf-8"))

def buildGallery(username, usernumber):
    path = "archive/" + username + "/files/"
    imgPath = "archive/" + username + "/img/"

    with open("archive/" + username + "/index.html", "wb") as indexFile:
        html = '<head><link rel="stylesheet" href="../../style.css"></head><body></body>'
        indexSoup = BeautifulSoup(html, "html.parser")

        header = indexSoup.new_tag("h1", string=username + " " + str(usernumber))
        title = indexSoup.new_tag("title", string="DAD Archive: " + header.string)
        indexSoup.head.append(title)
        indexSoup.body.append(header)

        container = indexSoup.new_tag("div", attrs={"class":"subContainer"})

        for file in sorted(glob.glob(path+'[0-9]*.html'), reverse=True):
            subNumber = file[file.rfind('/')+1:-5]
            subLink = indexSoup.new_tag("a", attrs={"class":"subLink"})

            subLink["href"] = "files/" + subNumber + ".html"

            subImg = indexSoup.new_tag("img", attrs={"loading":"lazy", "class":"subThumb"})

            imgLink = glob.glob(imgPath+subNumber+"*")
            if imgLink:
                imgLink = "img/" + imgLink[0][imgLink[0].rfind('/')+1:]
            else: 
                imgLink = glob.glob(imgPath+"explicit/"+subNumber+"*")
                if imgLink:
                    imgLink = "img/explicit/" + imgLink[0][imgLink[0].rfind('/')+1:]
                    subImg["class"] = subImg["class"] + ['explicit']
                else:
                    print("Error: image not found!")
            subImg["src"] = imgLink
            subLink.append(subImg)
            container.append(subLink)
        indexSoup.body.append(container)
        indexFile.write(indexSoup.prettify("utf-8"))

def main():
    forceFlag = 0
    buildOnly = 0
    overwrite = 0
    for i in range(len(sys.argv)):
        if (sys.argv[i][0] == '-') & (len(sys.argv[i]) > 1):
            match sys.argv[i][1]:
                case "f":
                    forceFlag = 1
                case "b":
                    buildOnly = 1
                case "o":
                    overwrite = 1
                case _:
                    print("Unknown flag option.")
        else:
            try: 
                usernumber = int(sys.argv[i])
            except:
                usernumber = 13688
                # this is triggered by the first argument "main.py"
                # so we won't move past this loop without a usernumber

    username = getUsername(usernumber)

    if (buildOnly):
        buildGallery(username, usernumber)
        exit()

    pagecount = getPageCount(usernumber)
    print("Downloading " + str(pagecount) + " pages of submissions from user " + username)
    if (forceFlag):
        print("Forcing past previously downloaded submissions.")

    os.makedirs('archive', exist_ok=True)
    os.makedirs('archive/' + username, exist_ok=True)
    os.makedirs('archive/' + username + '/files', exist_ok=True)
    os.makedirs('archive/' + username + '/img', exist_ok=True)
    os.makedirs('archive/' + username + '/img/explicit', exist_ok=True)

    for i in range(1,pagecount+1):
        print("Downloading page " + str(i) + " of " + str(pagecount))
        b = downloadPage(username, usernumber, i, forceFlag, overwrite)
        if (b == -1): break

    buildGallery(username, usernumber)

        
if __name__ == "__main__":
    main()