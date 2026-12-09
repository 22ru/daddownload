from bs4 import BeautifulSoup
import os
import re
import glob

def main():
    username = "ulala9"
    path = "archive/" + username + "/files/"
    imgPath = "archive/" + username + "/img/"
    indexFile = open("archive/" + username + "/index.html", "wb")


    html = '<head><link rel="stylesheet" href="../../style.css"></head><body></body>'

    indexSoup = BeautifulSoup(html, "html.parser")

    title = indexSoup.new_tag("h1")
    title.string = username
    indexSoup.body.append(title)


    for file in sorted(glob.glob(path+'[0-9]*.html'), reverse=True):
        subNumber = file[file.rfind('/')+1:-5]
        subLink = indexSoup.new_tag("a")
        #subLink.string = subNumber
        subLink["href"] = "files/" + subNumber + ".html"

        subImg = indexSoup.new_tag("img")

        imgLink = glob.glob(imgPath+subNumber+"*")
        if imgLink:
            #imgLink = imgLink[0]
            #imgLink = imgLink[imgLink.rfind('/')+1:]
            #imgLink = "img/" + imgLink
            #print(imgLink)

            imgLink = "img/" + imgLink[0][imgLink[0].rfind('/')+1:]
        else: 
            imgLink = glob.glob(imgPath+"explicit/"+subNumber+"*")
            if imgLink:
                #imgLink = imgLink[0]
                #imgLink = imgLink[imgLink.rfind('/')+1:]
                #imgLink = "img/explicit/" + imgLink
                #print(imgLink)
                imgLink = "img/explicit/" + imgLink[0][imgLink[0].rfind('/')+1:]
                subImg["class"] = ['explicit']
            else:
                print("ERROR! image not found!")
        subImg["src"] = imgLink
        subLink.append(subImg)
        indexSoup.body.append(subLink);

    indexFile.write(indexSoup.prettify("utf-8"))
    indexFile.close()

if __name__ == "__main__":
    main()

